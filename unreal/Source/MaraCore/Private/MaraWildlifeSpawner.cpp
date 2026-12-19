#include "MaraWildlifeSpawner.h"

#include <string>
#include <vector>

#include "CollisionQueryParams.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/HitResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "MaraDataRows.h"
#include "MaraSettings.h"
#include "MaraSpawn.h"
#include "MaraWildlifeSubsystem.h"
#include "MaraWorldSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogMaraSpawner, Log, All);

namespace
{
	/** Ground traces start and end this far above/below the spot (cm): the Mara's relief is well inside 2 km. */
	constexpr double TraceHalfCm = 200000.0;
	/** Re-trace the ground only when a member's spot moved more than this (cm). */
	constexpr double RetraceCm = 100.0;

	MaraTerritory::EState ToSimState(EMaraResidentState S)
	{
		switch (S)
		{
		case EMaraResidentState::OnKill: return MaraTerritory::EState::OnKill;
		case EMaraResidentState::Resting: return MaraTerritory::EState::Resting;
		default: return MaraTerritory::EState::Active;
		}
	}

	struct FPlaced
	{
		FString Key;
		FName Species;
		FVector Loc;   // unsnapped, Z of the group centre
		float Yaw;
		double DistM;
	};
}

AMaraWildlifeSpawner::AMaraWildlifeSpawner()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

void AMaraWildlifeSpawner::BeginPlay()
{
	Super::BeginPlay();
	LoadVisuals();
	Refresh();
}

void AMaraWildlifeSpawner::LoadVisuals()
{
	Visuals.Reset();
	const UMaraSettings* Settings = UMaraSettings::Get();
	const UDataTable* Table = Settings->SpeciesVisuals.LoadSynchronous();
	const UDataTable* Fauna = Settings->Fauna.LoadSynchronous();
	if (!Table)
	{
		UE_LOG(LogMaraSpawner, Warning, TEXT("No DT_SpeciesVisuals set in Project Settings > MARA: no animals."));
		return;
	}
	Table->ForeachRow<FMaraSpeciesVisualRow>(TEXT("MaraWildlifeSpawner"),
		[this, Fauna](const FName& Key, const FMaraSpeciesVisualRow& Row) {
			FMaraSpeciesVisual V;
			V.SpacingM = FMath::Max(0.5f, Row.SpacingM);
			V.WalkSpeedMps = FMath::Max(0.1f, Row.WalkSpeedMps);
			if (const FMaraFaunaRow* F = Fauna ? Fauna->FindRow<FMaraFaunaRow>(Key, TEXT("MaraWildlifeSpawner"), false)
			                                   : nullptr)
			{
				V.GroupSizeMin = FMath::Max(1, F->GroupSizeMin);
			}
			// 36 species, each a Blueprint and a mesh: loading them up front keeps the drive free of hitches.
			if (!Row.FullActorClass.IsNull())
			{
				V.FullClass = Row.FullActorClass.LoadSynchronous();
				LoadedAssets.Add(V.FullClass);
			}
			if (!Row.MidMesh.IsNull())
			{
				V.MidMesh = Row.MidMesh.LoadSynchronous();
				LoadedAssets.Add(V.MidMesh);
			}
			Visuals.Add(Key, V);
		});
}

void AMaraWildlifeSpawner::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	SinceRefresh += DeltaSeconds;
	if (SinceRefresh >= RefreshSeconds)
	{
		SinceRefresh = 0.f;
		Refresh();
	}
	MoveFullActors(DeltaSeconds);
}

void AMaraWildlifeSpawner::WarnOnce(FName Species, const TCHAR* Why)
{
	if (!Warned.Contains(Species))
	{
		Warned.Add(Species);
		UE_LOG(LogMaraSpawner, Warning, TEXT("%s: %s"), *Species.ToString(), Why);
	}
}

void AMaraWildlifeSpawner::Refresh()
{
	UWorld* World = GetWorld();
	UGameInstance* GI = GetGameInstance();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	UMaraWildlifeSubsystem* Wild = GI ? GI->GetSubsystem<UMaraWildlifeSubsystem>() : nullptr;
	const UMaraWorldSubsystem* WorldSys = GI ? GI->GetSubsystem<UMaraWorldSubsystem>() : nullptr;
	if (!Pawn || !Wild || !WorldSys)
	{
		return;
	}
	const FMaraWorldState& State = WorldSys->GetState();
	const uint32 Seed = (uint32)State.WorldSeed;
	const int32 Day = State.DayIndex;
	const FVector Here = Pawn->GetActorLocation();
	const double RangeM = MaraSpawn::MidM * (1.0 + MaraSpawn::Hysteresis);

	// 1. Every member that could be drawn: resident groups, then the herds a running event draws in.
	TArray<FPlaced> Placed;
	auto AddGroup = [&](const FString& Prefix, uint32 GroupId, FName Species, int32 Size,
	                    MaraTerritory::EState GroupState, const FVector& Centre) {
		const FMaraSpeciesVisual* V = Visuals.Find(Species);
		if (!V)
		{
			WarnOnce(Species, TEXT("no row in DT_SpeciesVisuals, not drawn"));
			return;
		}
		Size = FMath::Clamp(Size, 1, MaxMembersPerGroup);
		const std::vector<MaraSpawn::FMember> Members =
			MaraSpawn::MemberOffsets(Seed, GroupId, Day, Size, V->SpacingM, GroupState);
		for (int32 I = 0; I < (int32)Members.size(); ++I)
		{
			// Grid Y is south and so is the Landscape's +Y (it must be unrotated): offsets map straight across.
			const FVector Loc = Centre + FVector(Members[I].Dx * 100.0, Members[I].Dy * 100.0, 0.0);
			Placed.Add({FString::Printf(TEXT("%s#%d"), *Prefix, I), Species, Loc, (float)Members[I].HeadingDeg,
			            FVector::Dist2D(Loc, Here) / 100.0});
		}
	};

	for (const FMaraResidentSighting& S : Wild->GetResidentsNear(Here, (float)RangeM + 500.f))
	{
		const FString Name = S.Territory.ToString();
		AddGroup(Name, MaraTerritory::NameId(TCHAR_TO_ANSI(*Name)), S.Species, S.GroupSize, ToSimState(S.State),
		         S.WorldLocation);
	}
	for (const FMaraWorldEventInfo& E : Wild->GetTodaysEvents())
	{
		if (E.Phase != EMaraWorldEventPhase::Running || FVector::Dist2D(E.WorldLocation, Here) / 100.0 > RangeM + 500.0)
		{
			continue;
		}
		const FMaraWorldEffects Fx = Wild->GetEffectsAt(E.WorldLocation);
		for (const auto& Pair : Fx.Attraction)
		{
			const FString Prefix = FString::Printf(TEXT("Event:%s:%s"), *E.Event.ToString(), *Pair.Key.ToString());
			const FMaraSpeciesVisual* V = Visuals.Find(Pair.Key);
			const int32 Size = FMath::RoundToInt((V ? V->GroupSizeMin : 1) * (1.0 + Pair.Value) * EventGroupScale);
			AddGroup(Prefix, MaraTerritory::NameId(TCHAR_TO_ANSI(*Prefix)), Pair.Key, Size,
			         MaraTerritory::EState::Active, E.WorldLocation);
		}
	}

	// 2. Level of detail: distance with hysteresis, Full to the nearest within the budget.
	std::vector<MaraSpawn::FCandidate> Candidates;
	Candidates.reserve(Placed.Num());
	for (const FPlaced& P : Placed)
	{
		const FMaraLiveAnimal* Prev = Live.Find(P.Key);
		Candidates.push_back({std::string(TCHAR_TO_ANSI(*P.Key)), P.DistM, Prev ? Prev->Lod : MaraSpawn::LodNone});
	}
	const std::vector<int> Lods = MaraSpawn::AssignLods(Candidates, FullBudget);

	// 3. Apply: Full actors walk to their spots, Mid members become instances, the rest go.
	TSet<FString> Seen;
	TMap<FName, TArray<FTransform>> MidBySpecies;
	for (int32 I = 0; I < Placed.Num(); ++I)
	{
		const FPlaced& P = Placed[I];
		const FMaraSpeciesVisual& V = *Visuals.Find(P.Species);
		int32 Lod = Lods[I];
		if (Lod == MaraSpawn::LodFull && !V.FullClass)
		{
			Lod = MaraSpawn::LodMid;   // no model bought yet: the instanced mesh stands in
		}
		if (Lod == MaraSpawn::LodMid && !V.MidMesh)
		{
			WarnOnce(P.Species, TEXT("no MidMesh in DT_SpeciesVisuals, not drawn at mid range"));
			Lod = MaraSpawn::LodNone;
		}
		if (Lod == MaraSpawn::LodNone)
		{
			continue;   // dropped below with everything else not seen
		}
		Seen.Add(P.Key);
		FMaraLiveAnimal& A = Live.FindOrAdd(P.Key);
		const bool bNew = A.Species.IsNone();
		A.Species = P.Species;
		A.Yaw = P.Yaw;
		if (bNew || FVector::Dist2D(A.TracedFrom, P.Loc) > RetraceCm)
		{
			A.TracedFrom = P.Loc;
			if (!GroundAt(P.Loc, A.Target))
			{
				A.Target = P.Loc;
			}
		}
		if (Lod == MaraSpawn::LodFull)
		{
			if (!A.Actor)
			{
				A.Actor = TakeActor(P.Species, A.Target, A.Yaw);   // appears on its spot, then walks from there
			}
		}
		else
		{
			ReleaseActor(A);
			MidBySpecies.FindOrAdd(P.Species).Add(FTransform(FRotator(0.0, A.Yaw, 0.0), A.Target));
		}
		A.Lod = Lod;
	}

	TArray<FString> Gone;
	for (auto& Pair : Live)
	{
		if (!Seen.Contains(Pair.Key))
		{
			ReleaseActor(Pair.Value);
			Gone.Add(Pair.Key);
		}
	}
	for (const FString& Key : Gone)
	{
		Live.Remove(Key);
	}

	// Mid instances are rebuilt each refresh: a few hundred transforms twice a second is cheap.
	MidCount = 0;
	for (auto& Pair : MidComponents)
	{
		if (Pair.Value)
		{
			Pair.Value->ClearInstances();
		}
	}
	for (auto& Pair : MidBySpecies)
	{
		if (UHierarchicalInstancedStaticMeshComponent* Mid = MidFor(Pair.Key))
		{
			for (const FTransform& X : Pair.Value)
			{
				Mid->AddInstance(X, /*bWorldSpace=*/true);
			}
			MidCount += Pair.Value.Num();
		}
	}
}

void AMaraWildlifeSpawner::MoveFullActors(float DeltaSeconds)
{
	for (auto& Pair : Live)
	{
		FMaraLiveAnimal& A = Pair.Value;
		const FMaraSpeciesVisual* V = Visuals.Find(A.Species);
		if (!A.Actor || !V)
		{
			continue;
		}
		const FVector Cur = A.Actor->GetActorLocation();
		const FVector ToGo = A.Target - Cur;
		const double Dist = ToGo.Size();
		if (Dist > SnapDistanceM * 100.0)
		{
			A.Actor->SetActorLocationAndRotation(A.Target, FRotator(0.0, A.Yaw, 0.0));
		}
		else if (Dist > 10.0)
		{
			// Walk (real-time pace, not the 6x clock), facing the way it goes. The AnimBP reads the speed off the
			// actor's movement, so the walk cycle follows.
			const double Step = FMath::Min(Dist, (double)V->WalkSpeedMps * 100.0 * DeltaSeconds);
			const FVector Dir = ToGo / Dist;
			A.Actor->SetActorLocationAndRotation(Cur + Dir * Step, FRotator(0.0, Dir.Rotation().Yaw, 0.0));
		}
		else
		{
			const FRotator R = A.Actor->GetActorRotation();
			A.Actor->SetActorRotation(FRotator(0.0, FMath::FInterpTo((float)R.Yaw, A.Yaw, DeltaSeconds, 1.5f), 0.0));
		}
	}
}

bool AMaraWildlifeSpawner::GroundAt(const FVector& Loc, FVector& Out) const
{
	const UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	FHitResult Hit;
	FCollisionQueryParams Params(FName(TEXT("MaraWildlifeGround")), false, this);
	for (const auto& Pair : Live)
	{
		if (Pair.Value.Actor)
		{
			Params.AddIgnoredActor(Pair.Value.Actor);
		}
	}
	const FVector Top(Loc.X, Loc.Y, Loc.Z + TraceHalfCm);
	const FVector Bottom(Loc.X, Loc.Y, Loc.Z - TraceHalfCm);
	if (World->LineTraceSingleByChannel(Hit, Top, Bottom, ECC_WorldStatic, Params))
	{
		Out = Hit.ImpactPoint;
		return true;
	}
	return false;
}

AActor* AMaraWildlifeSpawner::TakeActor(FName Species, const FVector& Loc, float Yaw)
{
	const FRotator Rot(0.0, Yaw, 0.0);
	if (FMaraActorPool* Pool = Pools.Find(Species))
	{
		while (Pool->Free.Num() > 0)
		{
			AActor* A = Pool->Free.Pop();
			if (IsValid(A))
			{
				A->SetActorLocationAndRotation(Loc, Rot);
				A->SetActorHiddenInGame(false);
				A->SetActorTickEnabled(true);
				return A;
			}
		}
	}
	const FMaraSpeciesVisual* V = Visuals.Find(Species);
	UWorld* World = GetWorld();
	if (!V || !V->FullClass || !World)
	{
		return nullptr;
	}
	FActorSpawnParameters Params;
	Params.Owner = this;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	return World->SpawnActor<AActor>(V->FullClass, Loc, Rot, Params);
}

void AMaraWildlifeSpawner::ReleaseActor(FMaraLiveAnimal& Animal)
{
	AActor* A = Animal.Actor;
	Animal.Actor = nullptr;
	if (!IsValid(A))
	{
		return;
	}
	FMaraActorPool& Pool = Pools.FindOrAdd(Animal.Species);
	if (Pool.Free.Num() < PoolSizePerSpecies)
	{
		A->SetActorHiddenInGame(true);
		A->SetActorTickEnabled(false);
		Pool.Free.Add(A);
	}
	else
	{
		A->Destroy();
	}
}

UHierarchicalInstancedStaticMeshComponent* AMaraWildlifeSpawner::MidFor(FName Species)
{
	if (TObjectPtr<UHierarchicalInstancedStaticMeshComponent>* Found = MidComponents.Find(Species))
	{
		return *Found;
	}
	const FMaraSpeciesVisual* V = Visuals.Find(Species);
	if (!V || !V->MidMesh)
	{
		return nullptr;
	}
	UHierarchicalInstancedStaticMeshComponent* Mid = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
	if (!Mid)
	{
		return nullptr;
	}
	Mid->SetStaticMesh(V->MidMesh);
	Mid->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mid->SetCastShadow(true);
	const int32 CullCm = (int32)(MaraSpawn::MidM * (1.0 + MaraSpawn::Hysteresis) * 100.0);
	Mid->SetCullDistances(0, CullCm);
	Mid->SetupAttachment(GetRootComponent());
	Mid->RegisterComponent();
	MidComponents.Add(Species, Mid);
	return Mid;
}

int32 AMaraWildlifeSpawner::GetFullCount() const
{
	int32 N = 0;
	for (const auto& Pair : Live)
	{
		N += Pair.Value.Actor ? 1 : 0;
	}
	return N;
}
