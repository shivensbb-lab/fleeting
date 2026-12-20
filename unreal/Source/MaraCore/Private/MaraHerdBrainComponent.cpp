#include "MaraHerdBrainComponent.h"

#include "Engine/DataTable.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "CollisionQueryParams.h"
#include "Engine/HitResult.h"
#include "MaraHerd.h"
#include "MaraSettings.h"

namespace
{
	constexpr double CmPerM = 100.0;

	MaraHerd::EState ToState(EMaraAnimalReaction R) { return static_cast<MaraHerd::EState>(static_cast<uint8>(R)); }

	// Distance (m) and closing speed (m/s, > 0 when approaching) of a threat seen from the animal, on the ground plane.
	void DistClosing(const FVector& Me, const FVector& ThreatLoc, const FVector& ThreatVel, double& DistM, double& ClosingMps)
	{
		const FVector Off(Me.X - ThreatLoc.X, Me.Y - ThreatLoc.Y, 0.0);
		DistM = Off.Size2D() / CmPerM;
		const FVector Dir = Off.GetSafeNormal2D();
		ClosingMps = (ThreatVel.X * Dir.X + ThreatVel.Y * Dir.Y) / CmPerM;
	}
}

UMaraHerdBrainComponent::UMaraHerdBrainComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UMaraHerdBrainComponent::BeginPlay()
{
	Super::BeginPlay();
	LoadSpecies();
	if (AActor* Owner = GetOwner())
	{
		YawDeg = Owner->GetActorRotation().Yaw;
		if (GoalLocation == FVector::ZeroVector) GoalLocation = Owner->GetActorLocation();
	}
}

bool UMaraHerdBrainComponent::LoadSpecies()
{
	const UMaraSettings* S = UMaraSettings::Get();
	const UDataTable* B = S->SpeciesBehaviour.LoadSynchronous();
	const UDataTable* F = S->Fauna.LoadSynchronous();
	const UDataTable* V = S->SpeciesVisuals.LoadSynchronous();
	const FMaraSpeciesBehaviourRow* BR = B ? B->FindRow<FMaraSpeciesBehaviourRow>(Species, TEXT("Herd")) : nullptr;
	const FMaraFaunaRow* FR = F ? F->FindRow<FMaraFaunaRow>(Species, TEXT("Herd")) : nullptr;
	const FMaraSpeciesVisualRow* VR = V ? V->FindRow<FMaraSpeciesVisualRow>(Species, TEXT("Herd")) : nullptr;
	if (!BR || !FR || !VR) return false;
	WalkMps = BR->WalkMps;
	TrotMps = BR->TrotMps;
	RunMps = BR->RunMps;
	SprintMps = BR->SprintMps;
	VehicleReaction = BR->VehicleReaction;
	FootReaction = BR->FootReaction;
	VehicleAlertM = FR->FlightDistanceVehicle_m;
	FootAlertM = FR->AlertDistanceOnFoot_m;
	SpacingM = VR->SpacingM;
	bWalks = WalkMps > 0.f;
	return true;
}

void UMaraHerdBrainComponent::SetGroup(const TArray<FVector>& OtherMembers)
{
	Group = OtherMembers;
}

void UMaraHerdBrainComponent::SetThreats(bool bHasVehicle, FVector VehicleLocation, FVector VehicleVelocity,
                                         bool bHasPersonOnFoot, FVector PersonLocation, FVector PersonVelocity)
{
	bVehicle = bHasVehicle;
	VehicleLoc = VehicleLocation;
	VehicleVel = VehicleVelocity;
	bPerson = bHasPersonOnFoot;
	PersonLoc = PersonLocation;
	PersonVel = PersonVelocity;
}

float UMaraHerdBrainComponent::GroundZ(const FVector& AtCm, float FallbackZ) const
{
	const UWorld* World = GetWorld();
	if (!World) return FallbackZ;
	FHitResult Hit;
	FCollisionQueryParams Params(FName(TEXT("MaraHerdGround")), false, GetOwner());
	const FVector Start(AtCm.X, AtCm.Y, AtCm.Z + 500.0);
	const FVector End(AtCm.X, AtCm.Y, AtCm.Z - 2000.0);
	return World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params) ? static_cast<float>(Hit.ImpactPoint.Z)
	                                                                                  : FallbackZ;
}

void UMaraHerdBrainComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	AActor* Owner = GetOwner();
	if (!Owner || DeltaTime <= 0.f) return;
	const FVector Me = Owner->GetActorLocation();

	// 1. React: the worse of the vehicle and the person on foot, and remember which one to run from (or at)
	MaraHerd::EState NewState = MaraHerd::Calm;
	FVector Threat = Me;
	double D = 0, C = 0;
	if (bVehicle)
	{
		DistClosing(Me, VehicleLoc, VehicleVel, D, C);
		NewState = MaraHerd::ReactionState(ToState(VehicleReaction), D, VehicleAlertM, C);
		if (NewState != MaraHerd::Calm) Threat = VehicleLoc;
	}
	if (bPerson)
	{
		DistClosing(Me, PersonLoc, PersonVel, D, C);
		const MaraHerd::EState OnFoot = MaraHerd::ReactionState(ToState(FootReaction), D, FootAlertM, C);
		if (OnFoot > NewState)
		{
			NewState = OnFoot;
			Threat = PersonLoc;
		}
	}
	const EMaraAnimalReaction NewReaction = static_cast<EMaraAnimalReaction>(static_cast<uint8>(NewState));
	if (NewReaction != State)
	{
		State = NewReaction;
		OnReactionChanged.Broadcast(State);
	}
	if (!bWalks) return;  // perching birds: the flight code reads State

	// 2. Steer (metres), then put it back on the ground (cm)
	std::vector<std::pair<double, double>> Nb;
	Nb.reserve(Group.Num());
	for (const FVector& G : Group) Nb.emplace_back(G.X / CmPerM, G.Y / CmPerM);
	MaraHerd::FAnimal A{Me.X / CmPerM, Me.Y / CmPerM, VelX, VelY, YawDeg};
	A = MaraHerd::Step(A, GoalLocation.X / CmPerM, GoalLocation.Y / CmPerM, Nb, Threat.X / CmPerM, Threat.Y / CmPerM,
	                   NewState, MaraHerd::FSpeeds{WalkMps, TrotMps, RunMps, SprintMps}, SpacingM, DeltaTime);
	VelX = A.Vx;
	VelY = A.Vy;
	YawDeg = A.YawDeg;
	SpeedMps = static_cast<float>(std::hypot(VelX, VelY));
	Gait = MaraHerd::Gait(SpeedMps, WalkMps, TrotMps, RunMps);
	FVector To(A.Px * CmPerM, A.Py * CmPerM, Me.Z);
	To.Z = GroundZ(To, static_cast<float>(Me.Z));
	Owner->SetActorLocationAndRotation(To, FRotator(0.0, YawDeg, 0.0));
}
