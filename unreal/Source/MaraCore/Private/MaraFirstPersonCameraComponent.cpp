#include "MaraFirstPersonCameraComponent.h"

#include "GameFramework/Actor.h"
#include "MaraCamera.h"

UMaraFirstPersonCameraComponent::UMaraFirstPersonCameraComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UMaraFirstPersonCameraComponent::AddLook(float YawDeg, float PitchDeg)
{
	// The binoculars slow the look down with the zoom, so the view doesn't race past the animal
	const float Scale = bBinocularsUp ? CurrentFovDeg / BaseFovDeg : 1.f;
	const MaraCamera::FLook L =
		MaraCamera::ClampLook(LookYawDeg + YawDeg * Scale, LookPitchDeg + PitchDeg * Scale, bSeated);
	LookYawDeg = static_cast<float>(L.Yaw);
	LookPitchDeg = static_cast<float>(L.Pitch);
}

void UMaraFirstPersonCameraComponent::SetSeated(bool bInSeat)
{
	bSeated = bInSeat;
	LookYawDeg = 0.f;
	LookPitchDeg = 0.f;
}

void UMaraFirstPersonCameraComponent::TickComponent(float DeltaTime, ELevelTick TickType,
                                                    FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	const AActor* Owner = GetOwner();
	if (!Owner || DeltaTime <= 0.f) return;

	// Head bob only on foot (the vehicle's own suspension moves the seated camera)
	const double SpeedMps = bSeated ? 0.0 : Owner->GetVelocity().Size2D() / 100.0;
	StridePhase = MaraCamera::AdvancePhase(StridePhase, SpeedMps, DeltaTime);
	const MaraCamera::FBob Bob = MaraCamera::BobOffset(StridePhase, SpeedMps, Fatigue01);
	BobOffsetCm = FVector(0.0, Bob.Lateral * 100.0 * BobScale, Bob.Vertical * 100.0 * BobScale);

	const double Target = bBinocularsUp ? MaraCamera::BinocularFov(BaseFovDeg, BinocularMagnification) : BaseFovDeg;
	CurrentFovDeg = static_cast<float>(MaraCamera::SmoothDamp(CurrentFovDeg, Target, FovVelocity, ZoomSmoothTime, DeltaTime));
}
