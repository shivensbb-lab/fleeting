// MARA - safari vehicle state that sits beside the Chaos Vehicle movement: fuel, engine on/off, noise,
// distance, daily check, and random faults (DT_Vehicles / DT_VehicleFaults, chances from MaraScoring::FaultChance).
// Driving physics stay in Chaos Vehicle; this component only reads speed and the surface under the wheels.
//
// Not compiled yet (no .uproject in this repo).

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "MaraVehicleStateComponent.generated.h"

class UDataTable;

UENUM(BlueprintType)
enum class EMaraSurface : uint8
{
	Murram,          // red gravel road
	BlackCottonDry,
	BlackCottonWet,  // the classic Mara trap
	SandLugga,
	LongGrass,
	RiverFord
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnFault, FName, FaultRow);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FMaraOnOutOfFuel);

UCLASS(ClassGroup = (Mara), meta = (BlueprintSpawnableComponent))
class MARACORE_API UMaraVehicleStateComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UMaraVehicleStateComponent();

	/** DT_Vehicles row name, e.g. "KifaruLX". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") FName VehicleRow = TEXT("KifaruLX");

	UPROPERTY(BlueprintReadOnly, Category = "MARA") float FuelL = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") bool bEngineOn = false;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") bool bDailyCheckDone = false;
	UPROPERTY(BlueprintReadOnly, Category = "MARA") float KmToday = 0.f;
	/** Faults currently on the vehicle (DT_VehicleFaults row names) until fixed. */
	UPROPERTY(BlueprintReadOnly, Category = "MARA") TArray<FName> ActiveFaults;

	/** Set each frame (or on change) by the surface trace under the wheels. */
	UPROPERTY(BlueprintReadWrite, Category = "MARA") EMaraSurface Surface = EMaraSurface::Murram;

	UFUNCTION(BlueprintCallable, Category = "MARA") void SetEngineOn(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "MARA") void Refuel(float Litres);
	UFUNCTION(BlueprintCallable, Category = "MARA") void CompleteDailyCheck() { bDailyCheckDone = true; }
	UFUNCTION(BlueprintCallable, Category = "MARA") void FixFault(FName FaultRow) { ActiveFaults.Remove(FaultRow); }
	UFUNCTION(BlueprintCallable, Category = "MARA") void StartNewDay() { KmToday = 0.f; bDailyCheckDone = false; }

	/** 0..1 for the disturbance model: engine idle/driving noise, more when revving or stuck. */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetNoise() const;

	UPROPERTY(BlueprintAssignable) FMaraOnFault OnFault;
	UPROPERTY(BlueprintAssignable) FMaraOnOutOfFuel OnOutOfFuel;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void RollFaults(float Km);
	float RoughMult() const;
	float MudMult() const;

	UPROPERTY(Transient) TObjectPtr<UDataTable> VehicleTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> FaultTable;

	float FuelUseL100km = 14.f;
	float IdleFuelLph = 1.2f;
	float EngineNoise = 0.5f;
	float Reliability = 0.92f;
	float PendingKm = 0.f;
};
