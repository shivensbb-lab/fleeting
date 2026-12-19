// MARA - resident animals and the day's random events in the open world.
//
// Thin Unreal layer over MaraTerritory.h (tested against mara/sim/territory_sim.py). Nothing here is saved: the
// prides, leopards, herds and events are pure functions of the career's WorldSeed, the day and the minute, read from
// UMaraWorldSubsystem. Spawners ask GetResidentsNear() for what's around the vehicle; the radio, HUD and weather
// listen to OnWorldEventStarted / OnWorldEventEnded.
//
// Not compiled yet (no .uproject in this repo). Uses only Core/Engine APIs.

#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "MaraDataRows.h"
#include "MaraEffects.h"
#include "MaraTerritory.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "MaraWildlifeSubsystem.generated.h"

class UDataTable;
class UMaraWorldSubsystem;

UENUM(BlueprintType)
enum class EMaraResidentState : uint8
{
	Absent,   // out of its range today (wild dogs, mostly)
	OnKill,   // on a kill: stays there all day, for KillStayDays
	Active,   // out in its peak hours
	Resting   // at the day's resting spot
};

USTRUCT(BlueprintType)
struct FMaraResidentSighting
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Territory;
	UPROPERTY(BlueprintReadOnly) FName Species;
	UPROPERTY(BlueprintReadOnly) EMaraTerritoryKind Kind = EMaraTerritoryKind::Pride;
	UPROPERTY(BlueprintReadOnly) EMaraResidentState State = EMaraResidentState::Absent;
	/** At the Landscape's Z = 0: trace down for the ground before spawning. */
	UPROPERTY(BlueprintReadOnly) FVector WorldLocation = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly) float DistanceM = 0.f;
	UPROPERTY(BlueprintReadOnly) int32 GroupSize = 1;
};

UENUM(BlueprintType)
enum class EMaraWorldEventPhase : uint8
{
	Upcoming,
	Running,
	Finished,   // its time ran out
	Completed   // you dealt with it (CompleteWorldEvent)
};

USTRUCT(BlueprintType)
struct FMaraWorldEventInfo
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Event;
	UPROPERTY(BlueprintReadOnly) EMaraWorldEventCategory Category = EMaraWorldEventCategory::Wildlife;
	UPROPERTY(BlueprintReadOnly) int32 StartMinute = 0;
	UPROPERTY(BlueprintReadOnly) int32 DurationMinutes = 0;
	UPROPERTY(BlueprintReadOnly) FIntPoint Cell = FIntPoint::ZeroValue;
	/** A spot inside the cell at Z = 0; handlers snap it (a crossing point on the river, the office, the track). */
	UPROPERTY(BlueprintReadOnly) FVector WorldLocation = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly) float GoodwillReward = 0.f;
	UPROPERTY(BlueprintReadOnly) EMaraWorldEventPhase Phase = EMaraWorldEventPhase::Upcoming;
};

/** What the day's events do at one spot right now (MaraEffects.h). */
USTRUCT(BlueprintType)
struct FMaraWorldEffects
{
	GENERATED_BODY()

	/** Rain: black cotton turns to glue. Driving it anyway counts as wet ground for faults (and gets you stuck). */
	UPROPERTY(BlueprintReadOnly) bool bBlackCottonClosed = false;
	UPROPERTY(BlueprintReadOnly) bool bMinorTracksClosed = false;
	/** Flood: drifts across luggas are impassable. The route planner must go round. */
	UPROPERTY(BlueprintReadOnly) bool bDriftsClosed = false;
	/** Fire: no off-road driving on the burn. */
	UPROPERTY(BlueprintReadOnly) bool bOffRoadClosed = false;
	UPROPERTY(BlueprintReadOnly) float SpottingMult = 1.f;
	UPROPERTY(BlueprintReadOnly) float DriveSpeedMult = 1.f;
	UPROPERTY(BlueprintReadOnly) float FaultChanceMult = 1.f;
	/** Species -> extra density weight: spawn (1 + weight) times as many near here (herds at a crossing). */
	UPROPERTY(BlueprintReadOnly) TMap<FName, float> Attraction;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnWorldEvent, const FMaraWorldEventInfo&, Info);

UCLASS()
class MARACORE_API UMaraWildlifeSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Resident groups within range of a point right now, nearest first (absent groups left out). */
	UFUNCTION(BlueprintCallable, Category = "MARA|Wildlife")
	TArray<FMaraResidentSighting> GetResidentsNear(const FVector& WorldLocation, float RangeMeters) const;

	/** Where one group is right now (the radio: "the Ridge pride is on a kill by the lugga"). */
	UFUNCTION(BlueprintCallable, Category = "MARA|Wildlife")
	bool GetResident(FName Territory, FMaraResidentSighting& Out) const;

	/** Today's events (at most two), most important first. Empty on Crossing Day and before the open world. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Events")
	TArray<FMaraWorldEventInfo> GetTodaysEvents();

	/** You dealt with it (reported the snare, went to the meeting...): pays its goodwill if handled well. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Events")
	bool CompleteWorldEvent(FName Event, bool bHandledWell);

	/** Closures, visibility, speed, fault chance and attraction from running (and lingering) events here. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Events")
	FMaraWorldEffects GetEffectsAt(const FVector& WorldLocation) const;

	/** Fatigue (UMaraWorldSubsystem) times weather and smoke here: scales spotting range and reaction time. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Events")
	float GetSpottingMultiplierAt(const FVector& WorldLocation) const;

	UPROPERTY(BlueprintAssignable) FMaraOnWorldEvent OnWorldEventStarted;
	UPROPERTY(BlueprintAssignable) FMaraOnWorldEvent OnWorldEventEnded;

private:
	bool Tick(float DeltaSeconds);
	void BuildFromTables();
	/** Rolls the day's events again if the day (or career) changed since the last call. */
	void RefreshToday();
	/** Recomputes the active effect zones (called from Tick, so queries stay cheap). */
	void RefreshZones();
	FMaraResidentSighting MakeSighting(int32 Index, uint32 Seed, int32 Day, double Minute,
	                                   const FVector2D& FromKm) const;
	const UMaraWorldSubsystem* WorldSys() const;

	UPROPERTY(Transient) TObjectPtr<UDataTable> TerritoryTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> EventTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> EffectTable;

	// Core data (MaraTerritory.h), parallel to the name arrays.
	TArray<FName> TerritoryNames;
	TArray<FName> TerritorySpecies;
	TArray<EMaraTerritoryKind> TerritoryKinds;
	std::vector<MaraTerritory::FTerritory> Territories;

	TArray<FName> EventNames;
	TArray<EMaraWorldEventCategory> EventCategories;
	TArray<float> EventGoodwill;
	std::vector<MaraTerritory::FEvent> Events;
	/** Parallel to Events; nullptr where an event has no DT_EventEffects row. */
	std::vector<const MaraEffects::FEffectDef*> EventEffects;
	std::vector<MaraEffects::FEffectDef> EffectStorage;
	std::vector<MaraEffects::FZone> Zones;

	TArray<FName> AreaNames;
	std::vector<std::vector<MaraTerritory::FCell>> AreaCells;

	TArray<FMaraWorldEventInfo> Today;
	int32 TodayDay = -1;
	int32 TodaySeed = 0;
	bool bTodayOpenWorld = false;

	FTSTicker::FDelegateHandle TickHandle;
};
