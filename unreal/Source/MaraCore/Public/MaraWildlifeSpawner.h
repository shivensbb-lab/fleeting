// MARA - puts the resident animals (and the herds an event draws in) into the world around the player.
//
// Thin Unreal layer over MaraSpawn.h (tested against mara/sim/spawn_sim.py). Every RefreshSeconds it asks
// UMaraWildlifeSubsystem for the groups within 2.2 km, spreads each group's members round its centre (the same spot
// every time you come back), and gives each member a level of detail:
//   Full  (< 300 m, nearest 60):  a pooled Blueprint actor (skeletal mesh + AnimBP) that walks to its spot;
//   Mid   (< 2 km):               an instance of the species' vertex-animated mesh (one HISM per species);
//   None  (further):              nothing.
// A species with no Full class yet is drawn as Mid up close; one with no Mid mesh is skipped (logged once).
// Models come from DT_SpeciesVisuals (doc 09 lists what to buy). Place one in the persistent level.
//
// Not compiled in Unreal yet (no .uproject in this repo); it compiles against the stub engine in unreal/Tests.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MaraWildlifeSpawner.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;

/** One member on screen (Full or Mid). Keyed "<Territory>#<i>" or "Event:<Event>:<Species>#<i>". */
USTRUCT()
struct FMaraLiveAnimal
{
	GENERATED_BODY()

	/** Only while Full. */
	UPROPERTY() TObjectPtr<AActor> Actor;
	UPROPERTY() FName Species;
	UPROPERTY() int32 Lod = 0;
	/** Where it should stand, snapped to the ground (world space). */
	UPROPERTY() FVector Target = FVector::ZeroVector;
	UPROPERTY() float Yaw = 0.f;
	/** Unsnapped spot the Target was traced from: trace again only when this moves. */
	UPROPERTY() FVector TracedFrom = FVector::ZeroVector;
};

/** A DT_SpeciesVisuals row, loaded (plain C++, not reflected). */
struct FMaraSpeciesVisual
{
	float SpacingM = 5.f;
	float WalkSpeedMps = 1.2f;
	int32 GroupSizeMin = 1;           // from DT_Fauna, sizes event herds
	UClass* FullClass = nullptr;      // loaded in BeginPlay; kept alive by LoadedAssets
	UStaticMesh* MidMesh = nullptr;
};

/** Hidden Full actors of one species, ready for reuse. */
USTRUCT()
struct FMaraActorPool
{
	GENERATED_BODY()

	UPROPERTY() TArray<TObjectPtr<AActor>> Free;
};

UCLASS()
class MARACORE_API AMaraWildlifeSpawner : public AActor
{
	GENERATED_BODY()

public:
	AMaraWildlifeSpawner();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** How often the groups and LODs are recomputed (real seconds). Movement is smoothed every frame. */
	UPROPERTY(EditAnywhere, Category = "MARA") float RefreshSeconds = 0.5f;
	/** At most this many Full actors at once; the rest are drawn as Mid. */
	UPROPERTY(EditAnywhere, Category = "MARA") int32 FullBudget = 60;
	/** Big herds (buffalo up to 300) are drawn with at most this many animals per group. */
	UPROPERTY(EditAnywhere, Category = "MARA") int32 MaxMembersPerGroup = 150;
	/** A running event with AttractWeight W adds, per attracted species, a group of
	 *  round(DT_Fauna.GroupSizeMin * (1 + W) * EventGroupScale): ~4 lions but ~40 wildebeest at a crossing. */
	UPROPERTY(EditAnywhere, Category = "MARA") float EventGroupScale = 1.f;
	/** A Full actor further than this from its spot (a new day, a group that moved off) is placed, not walked. */
	UPROPERTY(EditAnywhere, Category = "MARA") float SnapDistanceM = 50.f;
	/** Hidden actors kept per species for reuse; extras are destroyed. */
	UPROPERTY(EditAnywhere, Category = "MARA") int32 PoolSizePerSpecies = 16;

	UFUNCTION(BlueprintCallable, Category = "MARA|Wildlife")
	int32 GetFullCount() const;

	UFUNCTION(BlueprintCallable, Category = "MARA|Wildlife")
	int32 GetMidCount() const { return MidCount; }

private:
	void LoadVisuals();
	void Refresh();
	void MoveFullActors(float DeltaSeconds);
	bool GroundAt(const FVector& Loc, FVector& Out) const;
	AActor* TakeActor(FName Species, const FVector& Loc, float Yaw);
	void ReleaseActor(FMaraLiveAnimal& Animal);
	UHierarchicalInstancedStaticMeshComponent* MidFor(FName Species);
	void WarnOnce(FName Species, const TCHAR* Why);

	TMap<FName, FMaraSpeciesVisual> Visuals;
	TSet<FName> Warned;
	float SinceRefresh = 0.f;
	int32 MidCount = 0;

	UPROPERTY() TMap<FString, FMaraLiveAnimal> Live;
	UPROPERTY() TMap<FName, FMaraActorPool> Pools;
	UPROPERTY() TMap<FName, TObjectPtr<UHierarchicalInstancedStaticMeshComponent>> MidComponents;
	/** Keeps the loaded classes and meshes from being garbage-collected. */
	UPROPERTY() TArray<TObjectPtr<UObject>> LoadedAssets;
};
