#include "MaraSunDriver.h"

#include "Components/LightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "MaraWorldSubsystem.h"

AMaraSunDriver::AMaraSunDriver()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.25f;  // the sun moves ~0.25 deg per game minute: 4 updates a second is plenty
}

void AMaraSunDriver::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const UGameInstance* GI = GetGameInstance();
	const UMaraWorldSubsystem* WorldSys = GI ? GI->GetSubsystem<UMaraWorldSubsystem>() : nullptr;
	if (!Sun || !WorldSys)
	{
		return;
	}
	float Elevation = 0.f;
	Sun->SetActorRotation(WorldSys->GetSunLightRotation(Elevation));
	if (ULightComponent* Light = Sun->GetLightComponent())
	{
		const float T = FMath::Clamp((Elevation - FadeEndElevation) / (FadeStartElevation - FadeEndElevation), 0.f, 1.f);
		Light->SetIntensity(DayLux * T);
	}
}
