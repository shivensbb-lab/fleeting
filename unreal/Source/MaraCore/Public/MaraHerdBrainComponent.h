// MARA - the close-up brain of one animal (Full level of detail): how it reacts to the guide's vehicle and to
// people on foot, and how it steers with its group. The maths is MaraHerd.h (ported from mara/sim/herd_sim.py and
// checked on shared vectors); this component feeds it from the world and moves the actor, kept on the ground by a
// trace. The AnimBP reads State, SpeedMps and Gait.
//
// The wildlife spawner adds this to each Full-detail animal and calls SetGroup/SetThreats; everything else is
// automatic. Perching birds (WalkMps 0) don't steer on the ground: the flight code reads State instead.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "MaraDataRows.h"
#include "MaraHerdBrainComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnReactionChanged, EMaraAnimalReaction, NewState);

UCLASS(ClassGroup = (Mara), meta = (BlueprintSpawnableComponent))
class MARACORE_API UMaraHerdBrainComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UMaraHerdBrainComponent();

	/** DT_Fauna / DT_SpeciesBehaviour / DT_SpeciesVisuals row name, e.g. "Elephant". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") FName Species;

	/** Where the animal wants to be (its spot in the group, from the spawner); world space, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") FVector GoalLocation = FVector::ZeroVector;

	/** Ignore = calm; then Watch, MoveOff, Flee, MockCharge, Charge (doc 15). */
	UPROPERTY(BlueprintReadOnly, Category = "MARA") EMaraAnimalReaction State = EMaraAnimalReaction::Ignore;
	/** Ground speed, m/s. */
	UPROPERTY(BlueprintReadOnly, Category = "MARA") float SpeedMps = 0.f;
	/** 0 idle, 1 walk, 2 trot, 3 run or gallop, 4 sprint: what the AnimBP blends toward. */
	UPROPERTY(BlueprintReadOnly, Category = "MARA") int32 Gait = 0;
	/** False for perching birds: the flight code moves them. */
	UPROPERTY(BlueprintReadOnly, Category = "MARA") bool bWalks = true;

	/** The rest of the group (world space, cm). Set by the spawner when members move; cheap to call each frame. */
	UFUNCTION(BlueprintCallable, Category = "MARA") void SetGroup(const TArray<FVector>& OtherMembers);

	/** Where the guide's vehicle and any people on foot are (world space, cm/s for velocities). */
	UFUNCTION(BlueprintCallable, Category = "MARA")
	void SetThreats(bool bHasVehicle, FVector VehicleLocation, FVector VehicleVelocity, bool bHasPersonOnFoot,
	                FVector PersonLocation, FVector PersonVelocity);

	UPROPERTY(BlueprintAssignable) FMaraOnReactionChanged OnReactionChanged;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	bool LoadSpecies();
	float GroundZ(const FVector& AtCm, float FallbackZ) const;

	// From the tables (metres, m/s)
	float WalkMps = 1.2f, TrotMps = 3.f, RunMps = 8.f, SprintMps = 12.f;
	float SpacingM = 5.f, VehicleAlertM = 20.f, FootAlertM = 50.f;
	EMaraAnimalReaction VehicleReaction = EMaraAnimalReaction::Watch;
	EMaraAnimalReaction FootReaction = EMaraAnimalReaction::Flee;

	TArray<FVector> Group;
	bool bVehicle = false, bPerson = false;
	FVector VehicleLoc, VehicleVel, PersonLoc, PersonVel;
	double VelX = 0, VelY = 0, YawDeg = 0;  // m/s
};
