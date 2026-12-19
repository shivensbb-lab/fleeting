// MARA - points the sky rig's sun at the real solar position for the open-world clock (Mara, East Africa Time).
// Place one in the persistent level and assign the DirectionalLight that mara_sky_rig.py created.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MaraSunDriver.generated.h"

class ADirectionalLight;

UCLASS()
class MARACORE_API AMaraSunDriver : public AActor
{
	GENERATED_BODY()

public:
	AMaraSunDriver();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, Category = "MARA") TObjectPtr<ADirectionalLight> Sun;

	/** Sun intensity (lux) is faded to 0 between these elevations so night is dark (the moon is a separate light). */
	UPROPERTY(EditAnywhere, Category = "MARA") float DayLux = 120000.f;
	UPROPERTY(EditAnywhere, Category = "MARA") float FadeStartElevation = 2.f;
	UPROPERTY(EditAnywhere, Category = "MARA") float FadeEndElevation = -6.f;
};
