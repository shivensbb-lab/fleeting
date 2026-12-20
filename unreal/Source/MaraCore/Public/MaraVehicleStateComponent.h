// MARA - safari vehicle state that sits beside the Chaos Vehicle movement: fuel, engine on/off, noise,
// distance, daily check, and random faults (DT_Vehicles / DT_VehicleFaults, chances from MaraScoring::FaultChance).
// Driving physics stay in Chaos Vehicle; this component reads speed and the surface under the wheels and hands
// back grip, drag and top speed for the surface and drive mode (MaraVehicle.h, ported from vehicle_sim.py), makes
// bogging down likelier in 2H or at a crawl, and fines speeding (10 s over the limit = one park-rule breach).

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

UENUM(BlueprintType)
enum class EMaraDriveMode : uint8
{
	TwoHigh,   // 2H: rear-wheel drive, for roads
	FourHigh,  // 4H: all four wheels
	FourLow    // 4L: low range, for mud, sand and fords (tops out near 30 km/h)
};

UENUM(BlueprintType)
enum class EMaraFordResult : uint8
{
	Ok,
	TooDeep,  // deeper than the wading depth: don't
	TooFast   // the bow wave swamps the air intake: slow to a walk
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnSpeeding, float, LimitKmh);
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

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") EMaraDriveMode DriveMode = EMaraDriveMode::TwoHigh;
	/** Only works in 4H or 4L; limits the steering to half lock while on. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "MARA") bool bDiffLock = false;
	/** Set by the road graph for where you are (road 50, track 40, off-road 25 km/h; game values, to check). */
	UPROPERTY(BlueprintReadWrite, Category = "MARA") float SpeedLimitKmh = 40.f;

	/** For the Chaos Vehicle wheels: tyre friction multiplier for this surface, mode and diff lock. */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetGripMultiplier() const;
	/** For Chaos Vehicle: rolling-resistance multiplier for this surface. */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetDragMultiplier() const;
	/** What the vehicle can sensibly do here (cruise assist and AI guides hold to it). */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetSensibleTopSpeedKmh() const;
	/** 1 = full steering lock, 0.5 with the diff lock on. */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetMaxSteer() const;
	/** Before driving into a river: is it shallow enough, and are you slow enough? */
	UFUNCTION(BlueprintPure, Category = "MARA") EMaraFordResult CheckFord(float WaterDepthMm) const;

	UFUNCTION(BlueprintCallable, Category = "MARA") void SetEngineOn(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "MARA") void Refuel(float Litres);
	UFUNCTION(BlueprintCallable, Category = "MARA") void CompleteDailyCheck() { bDailyCheckDone = true; }
	UFUNCTION(BlueprintCallable, Category = "MARA") void FixFault(FName FaultRow) { ActiveFaults.Remove(FaultRow); }
	UFUNCTION(BlueprintCallable, Category = "MARA") void StartNewDay() { KmToday = 0.f; bDailyCheckDone = false; }

	/** 0..1 for the disturbance model: engine idle/driving noise, more when revving or stuck. */
	UFUNCTION(BlueprintPure, Category = "MARA") float GetNoise() const;

	UPROPERTY(BlueprintAssignable) FMaraOnFault OnFault;
	UPROPERTY(BlueprintAssignable) FMaraOnOutOfFuel OnOutOfFuel;
	/** Fired once per speeding breach (the fine is already taken). */
	UPROPERTY(BlueprintAssignable) FMaraOnSpeeding OnSpeeding;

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
	float TopSpeedKmh = 120.f;
	float WadingDepthMm = 700.f;
	double SpeedingTimerS = 0.0;
};
