// MARA - first-person view on foot and in the vehicle (doc 14 §7). The maths is MaraCamera.h (ported from
// mara/sim/camera_sim.py and checked on shared vectors); this component works out the head bob, the field of view
// (binoculars zoom smoothly) and the clamped look direction each frame. The character or vehicle Blueprint applies
// them to its camera: BobOffsetCm to the camera's relative location, CurrentFovDeg to its field of view, and
// LookYawDeg / LookPitchDeg (relative to the body, or the vehicle's nose when seated) to its relative rotation.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "MaraFirstPersonCameraComponent.generated.h"

UCLASS(ClassGroup = (Mara), meta = (BlueprintSpawnableComponent))
class MARACORE_API UMaraFirstPersonCameraComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UMaraFirstPersonCameraComponent();

	/** Sitting in the vehicle: the head turns up to 150 degrees each way. False on foot or standing at the hatch. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") bool bSeated = false;
	/** 0 rested .. 1 exhausted (from the day's hours awake); a tired guide's head bobs more. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA", meta = (ClampMin = "0", ClampMax = "1")) float Fatigue01 = 0.f;
	/** Horizontal field of view without binoculars. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") float BaseFovDeg = 90.f;
	/** The guide's issued binoculars; a better pair bought with salary can raise it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") float BinocularMagnification = 8.f;
	/** Seconds the zoom takes to settle (no overshoot). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") float ZoomSmoothTime = 0.18f;
	/** Scale the bob for players who want less motion (accessibility); 0 turns it off. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA", meta = (ClampMin = "0", ClampMax = "1")) float BobScale = 1.f;

	UPROPERTY(BlueprintReadOnly, Category = "MARA") FVector BobOffsetCm = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") float CurrentFovDeg = 90.f;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") float LookYawDeg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") float LookPitchDeg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") bool bBinocularsUp = false;

	/** Mouse or stick input, in degrees. */
	UFUNCTION(BlueprintCallable, Category = "MARA") void AddLook(float YawDeg, float PitchDeg);
	UFUNCTION(BlueprintCallable, Category = "MARA") void SetBinocularsUp(bool bUp) { bBinocularsUp = bUp; }
	/** Getting in or out of the vehicle: face forward again so the seated limits start from the nose. */
	UFUNCTION(BlueprintCallable, Category = "MARA") void SetSeated(bool bInSeat);

protected:
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	double StridePhase = 0.0;
	double FovVelocity = 0.0;
};
