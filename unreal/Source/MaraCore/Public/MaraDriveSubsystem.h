// MARA - one game drive: sightings, animal stress/habituation, guests' satisfaction, stars and tips.
// All maths comes from MaraScoring.h (tested against the Python model); this class only keeps state and
// reads the DataTables. Gameplay code (vehicle, animals, UI) calls it; it never moves actors itself.
//
// Typical flow (Blueprint or C++):
//   StartDrive(Guests, Month, Rain)  ->  for each sighting: ReportSighting(...)  ->  EndDrive() -> results
//
// Not compiled yet (no .uproject in this repo). Uses only Core/Engine APIs.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "MaraDataRows.h"
#include "MaraDriveSubsystem.generated.h"

class UDataTable;

UENUM(BlueprintType)
enum class EMaraSightingOutcome : uint8
{
	Stayed,
	MovedOff,
	Fled
};

/** What the vehicle did at one sighting. Filled by the vehicle/sighting gameplay code. */
USTRUCT(BlueprintType)
struct FMaraSightingReport
{
	GENERATED_BODY()

	/** DT_Fauna row name, e.g. "Leopard". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Species;
	/** DT_SightingBehaviour row name, e.g. "Hunting". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Behaviour = TEXT("Resting");
	/** Closest distance the guide's vehicle came to the animal, metres. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float ClosestDistanceM = 30.f;
	/** Other vehicles present while we were there (not counting ours). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 OtherVehicles = 0;
	/** 0..1 engine idling, revving, loud guests, fast approach. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Noise = 0.1f;
	/** Local time of day, hours (e.g. 6.5). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float LocalHour = 7.f;
	/** Minutes since the drive started. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float DriveMinute = 0.f;
	/** 0..1 how well the guide explained it (dialogue choices / journal facts used). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Interpretation = 0.6f;
};

USTRUCT(BlueprintType)
struct FMaraSightingResult
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) float Stress = 0.f;
	UPROPERTY(BlueprintReadOnly) EMaraSightingOutcome Outcome = EMaraSightingOutcome::Stayed;
	UPROPERTY(BlueprintReadOnly) float Value = 0.f;
	UPROPERTY(BlueprintReadOnly) bool bRuleBreach = false;
	UPROPERTY(BlueprintReadOnly) float HabituationAfter = 0.f;
};

/** One guest in the vehicle for this drive. */
USTRUCT(BlueprintType)
struct FMaraGuestState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString DisplayName;
	/** DT_GuestArchetypes row name. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Archetype;
	UPROPERTY(BlueprintReadOnly) float Satisfaction = 0.f;
	UPROPERTY(BlueprintReadOnly) float Fear = 0.f;
	UPROPERTY(BlueprintReadOnly) float Stars = 0.f;
	UPROPERTY(BlueprintReadOnly) float TipUSD = 0.f;
	UPROPERTY(BlueprintReadOnly) TMap<FName, int32> TimesSeen;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FMaraOnSighting, const FMaraSightingReport&, Report,
                                             const FMaraSightingResult&, Result);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnParkBreach, EMaraParkBreach, Breach);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnDriveEnded, const TArray<FMaraGuestState>&, Guests);

UCLASS()
class MARACORE_API UMaraDriveSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Starts a drive. Month 1..12; Rain 0..1 (from the climate system or DT_Seasonality LongRains). */
	UFUNCTION(BlueprintCallable, Category = "MARA|Drive")
	void StartDrive(const TArray<FMaraGuestState>& InGuests, int32 Month, float Rain, float DriveLengthHours = 3.5f);

	/** Call once per sighting when the vehicle leaves it. Updates the animal's habituation and every guest. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Drive")
	FMaraSightingResult ReportSighting(const FMaraSightingReport& Report);

	/** Call when the vehicle gets back to camp. Works out stars and tips. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Drive")
	TArray<FMaraGuestState> EndDrive(float DrivingNoise);

	/** Expected sightings of a species on a 3.5 h drive now (Poisson lambda), for spawning and radio rumours. */
	UFUNCTION(BlueprintPure, Category = "MARA|Ecology")
	float ExpectedEncounters(FName Species, int32 Month, float LocalHour) const;

	UFUNCTION(BlueprintPure, Category = "MARA|Ecology")
	float GetHabituation(FName Species) const;

	// --- Reserve rules (MaraParkRules.h, tested against mara/sim/park_rules.py) ---

	/** Gate check: tickets from 06:00, no entry after 18:30. DayMinute = minutes since midnight. */
	UFUNCTION(BlueprintPure, Category = "MARA|Park rules")
	static bool MayEnterReserve(int32 DayMinute);

	/** True if the vehicle is still inside the reserve at 19:00 or later (or before 06:00). */
	UFUNCTION(BlueprintPure, Category = "MARA|Park rules")
	static bool IsAfterCurfew(int32 DayMinute, bool bInReserve);

	/** May the vehicle leave the track here? LowUse zone only, only to approach lion/leopard/cheetah, never within
	 *  1.5 km of the Mara River. Always true outside the reserve (conservancy rules are the area's own). */
	UFUNCTION(BlueprintPure, Category = "MARA|Park rules")
	static bool IsOffRoadAllowed(bool bInReserve, EMaraReserveZone Zone, float DistToMaraRiverM, bool bApproachingBigCat);

	/** Worst rule broken at a busy sighting: 25 m from big cats, 5 vehicles max, others wait 100 m back,
	 *  15 min (10 in the Mara Triangle) once someone is waiting. */
	UFUNCTION(BlueprintPure, Category = "MARA|Park rules")
	static EMaraParkBreach CheckSighting(int32 OthersAtSighting, int32 OthersWaiting, float MinutesHere,
	                                     float DistanceToAnimalM, bool bBigCat, bool bInMaraTriangle);

	/** Records a breach on this drive (it lowers the guests' stars like a too-close sighting) and tells listeners,
	 *  e.g. the radio, so a ranger can call it in. Ignores EMaraParkBreach::None. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Park rules")
	void ReportParkBreach(EMaraParkBreach Breach);

	UPROPERTY(BlueprintAssignable) FMaraOnParkBreach OnParkBreach;

	UPROPERTY(BlueprintAssignable) FMaraOnSighting OnSighting;
	UPROPERTY(BlueprintAssignable) FMaraOnDriveEnded OnDriveEnded;

	UFUNCTION(BlueprintPure, Category = "MARA|Drive")
	const TArray<FMaraGuestState>& GetGuests() const { return Guests; }

	/** Whole habituation map, so the open-world save can keep it between sessions. */
	UFUNCTION(BlueprintPure, Category = "MARA|Ecology")
	TMap<FName, float> GetAllHabituation() const { return Habituation; }

	UFUNCTION(BlueprintCallable, Category = "MARA|Ecology")
	void SetAllHabituation(const TMap<FName, float>& In) { Habituation = In; }

private:
	UPROPERTY(Transient) TObjectPtr<UDataTable> FaunaTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> SeasonTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> BehaviourTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> GuestTable;

	/** Per-species habituation; carries over between drives (save it with the game). */
	UPROPERTY() TMap<FName, float> Habituation;

	UPROPERTY() TArray<FMaraGuestState> Guests;

	float DriveRain = 0.f;
	float DriveLengthMin = 210.f;
	float LastSightingMinute = 0.f;
	float LongestGapMin = 0.f;
	int32 Breaches = 0;
	int32 Fled = 0;
	bool bDriveActive = false;
};
