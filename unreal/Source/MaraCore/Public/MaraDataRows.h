// MARA - Safari Guide Simulator
// DataTable row structs. Each struct's property names match the CSV headers in /mara/data/ exactly,
// so in the editor: Import -> pick the CSV -> "DataTable" -> choose the row struct below.
// The first CSV column ("Name") becomes the row name.
//
// Pipe-separated columns (PeakHours, Habitats, WishlistTags, AppliesTo) are kept as FString for a
// clean CSV round-trip; parse them once at load (see UMaraDataLibrary::SplitPipe in the design notes).
//
// Not compiled yet: there is no .uproject in the repo. Drop into a C++ module named MaraCore
// (MARACORE_API) once the project exists, and add "GameplayTags" if you switch tags to FGameplayTag.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "MaraWorldTypes.h"
#include "MaraDataRows.generated.h"

class AActor;
class UStaticMesh;

UENUM(BlueprintType)
enum class EMaraFaunaTier : uint8
{
	Apex,
	Megafauna,
	Plains,
	Small,
	Bird,
	Rare
};

UENUM(BlueprintType)
enum class EMaraThreatLevel : uint8
{
	Passive,
	Neutral,
	Aggressive,
	Ambush
};

UENUM(BlueprintType)
enum class EMaraActivityPattern : uint8
{
	Diurnal,
	Nocturnal,
	Crepuscular,
	Cathemeral
};

UENUM(BlueprintType)
enum class EMaraAnimalReaction : uint8
{
	Ignore,
	Watch,
	MoveOff,
	Flee,
	MockCharge,
	Charge
};

/** DT_Fauna.csv - one row per species. Distances in metres; values are tuning starting points. */
USTRUCT(BlueprintType)
struct FMaraFaunaRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identity") FText CommonName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identity") FText ScientificName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identity") EMaraFaunaTier Tier = EMaraFaunaTier::Plains;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Threat") EMaraThreatLevel ThreatLevel = EMaraThreatLevel::Passive;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Activity") EMaraActivityPattern Activity = EMaraActivityPattern::Diurnal;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Social") int32 GroupSizeMin = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Social") int32 GroupSizeMax = 1;

	/** Animal becomes alert to a person on foot inside this distance (threat ladder starts). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Distances") float AlertDistanceOnFoot_m = 50.f;
	/** A careful, seated-guest vehicle closer than this makes the animal move off (scaled by habituation). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Distances") float FlightDistanceVehicle_m = 20.f;
	/** Conservancy/ethics minimum approach. Closer = rule breach + disturbance stress. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Distances") float MinApproachVehicle_m = 20.f;

	/** Points for a plain, resting sighting before behaviour/light/exclusivity multipliers. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float BaseSightingValue = 10.f;
	/** Expected sightings per 3.5 h drive in the home conservancy in peak dry season (Poisson lambda). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float EncountersPerDrive = 0.5f;
	/** 0..1 multiplier on disturbance stress gained from vehicles, noise and crowding. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float StressSensitivity = 0.5f;
	/** 0..1 starting habituation to vehicles; erodes with stress, recovers slowly. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float DefaultHabituation = 0.7f;

	/** e.g. "5-9|16-20": local hours of peak activity (inclusive start, exclusive end). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Activity") FString PeakHours;
	/** e.g. "Riverine|Thicket": habitat tags matched against PCG biome tags. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ecology") FString Habitats;
	/** Name of a DT_Seasonality row that scales EncountersPerDrive by month, or None. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ecology") FName Seasonal;
};

/** DT_Seasonality.csv - monthly 0..1 weights. */
USTRUCT(BlueprintType)
struct FMaraSeasonalityRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Jan = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Feb = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Mar = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Apr = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float May = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Jun = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Jul = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Aug = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Sep = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Oct = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Nov = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") float Dec = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Months") FString Notes;

	/** Month is 1..12. */
	float ForMonth(int32 Month) const
	{
		const float V[12] = {Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec};
		return V[FMath::Clamp(Month, 1, 12) - 1];
	}
};

/** DT_SightingBehaviour.csv - what the animal is doing multiplies the sighting's value. */
USTRUCT(BlueprintType)
struct FMaraSightingBehaviourRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float ValueMultiplier = 1.f;
	/** Typical minutes the behaviour lasts before the animal changes state. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float BaseDurationMin = 30.f;
	/** Added to a photo's 0..1 score when captured during this behaviour. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") float PhotoBonus = 0.f;
	/** "Any" or pipe-separated EMaraFaunaTier names. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sighting") FString AppliesTo;
};

/** DT_GuestArchetypes.csv - weights the satisfaction model uses per guest type. */
USTRUCT(BlueprintType)
struct FMaraGuestArchetypeRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guest") FText DisplayName;
	/** Minutes of empty driving/waiting before patience is gone. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guest") float PatienceMinutes = 60.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guest") float BaseFear = 0.2f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float ComfortWeight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float SightingWeight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float BehaviourWeight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float BirdWeight = 0.5f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float PhotoWeight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float InterpretationWeight = 1.f;
	/** How much other vehicles at a sighting hurt this guest's enjoyment. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weights") float CrowdPenalty = 1.f;
	/** Pipe-separated DT_Fauna row names. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guest") FString WishlistTags;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guest") float TipBaseUSD = 40.f;
};

/** DT_Vehicles.csv - original vehicle designs (no real brands). */
USTRUCT(BlueprintType)
struct FMaraVehicleRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Vehicle") FText DisplayName;
	/** GameDrive | Utility | Ranger */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Vehicle") FName Role;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Vehicle") int32 GuestSeats = 6;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fuel") float FuelTankL = 130.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fuel") float FuelUseL100km = 14.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fuel") float IdleFuelLph = 1.2f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Handling") float TopSpeedKmh = 120.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Handling") float GroundClearanceMm = 230.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Handling") float WadingDepthMm = 700.f;
	/** 0..1, feeds guest Comfort on rough ground. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guests") float Comfort = 0.6f;
	/** 0..1, idle/driving noise added to disturbance stress. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wildlife") float EngineNoise = 0.5f;
	/** 0..1, how un-vehicle-like the shape is to animals (pop-tops with standing guests are worse). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wildlife") float SilhouetteDisturbance = 0.2f;
	/** 0..1, multiplies out fault chances (1 = never breaks). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Faults") float BaseReliability = 0.9f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Economy") int32 CostKES = 0;
	/** Start | career grade name | RivalOnly | NPC */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Economy") FName Unlock;
};

/** DT_VehicleFaults.csv - chance per 100 km, scaled by ground, mud and skipped daily checks. */
USTRUCT(BlueprintType)
struct FMaraVehicleFaultRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float BasePer100km = 0.1f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float RoughGroundMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float MudMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float SkippedCheckMult = 1.f;
	/** 0 = can't be fixed in the field. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float FieldFixMinutes = 20.f;
	/** Fixing it puts the guide on foot: full threat model applies. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") bool PlayerMustGetOut = true;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") bool DrivableAfter = true;
	/** 0..1, guest comfort/fear hit and reputation impact. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fault") float Severity = 0.3f;
};

/** DT_Dialogue.csv - one spoken line or one player choice (doc 08). Lines are data so writers and the Maa
 *  consultant can edit them without code. Choices sharing a ChoiceGroup are offered together. */
USTRUCT(BlueprintType)
struct FMaraDialogueRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") int32 Beat = 0;
	/** Cast id: Player, Saitoti, MamaNjeri, Kamau, RangerChebet, Arjun, Priya, Lars, Margaret. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FName Speaker;
	/** English | Swahili | Maa */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FName Language;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FText Line;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") bool IsChoice = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FName ChoiceGroup;
	/** Flags that must all be true, joined by '&' (e.g. "PromisedLions&NoLion"). Empty = always. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FString Conditions;
	/** "Key:value" pairs joined by '|' (e.g. "Fear.Margaret:-0.1|Goodwill.Network:+0.05"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FString Effects;
	/** Row to play next, or a ChoiceGroup to offer. Empty = back to gameplay. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") FName Next;
	/** Must be checked by a native speaker before recording. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dialogue") bool NeedsReview = false;
};

/** DT_Career.csv - guide grades. Salary is the only money in the game (Shiv's rule). */
USTRUCT(BlueprintType)
struct FMaraCareerRow : public FTableRowBase
{
	GENERATED_BODY()

	/** 0 = Spotter ... 4 = Head guide. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Career") int32 Rank = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Career") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pay") int32 MonthlySalaryKES = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pay") float YearlyRaisePct = 5.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pay") int32 MaxRaiseSteps = 5;
	/** Requirements to sit the exam INTO this grade (measured in the grade below). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Exam") int32 ExamMinDaysInGrade = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Exam") float ExamMinAvgStars = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Exam") int32 ExamMaxSeriousBreaches = 99;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Career") FString Notes;
};

UENUM(BlueprintType)
enum class EMaraAreaKind : uint8
{
	Conservancy,
	Reserve,
	Partner
};

/** Reserve management zone (Maasai Mara National Reserve Management Plan 2023-32). Order matches MaraParkRules::EZone. */
UENUM(BlueprintType)
enum class EMaraReserveZone : uint8
{
	None,
	HighUse,
	LowUse
};

/** A reserve rule the guide broke. Order matches MaraParkRules::EBreach. */
UENUM(BlueprintType)
enum class EMaraParkBreach : uint8
{
	None,
	AfterCurfew,
	OffRoad,
	TooCloseToCat,
	SightingFull,
	Overstayed
};

/** DT_Areas.csv - open-world areas on the 9x9 terrain grid; each unlocks by grade, days worked and goodwill. */
USTRUCT(BlueprintType)
struct FMaraAreaRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Area") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Area") EMaraAreaKind Kind = EMaraAreaKind::Reserve;
	/** Grid rectangles "c0-c1/r0-r1" joined by '|' (cells of the mara_world_x{c}_y{r} tiles). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Area") FString Cells;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Unlock") int32 UnlockRank = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Unlock") int32 UnlockDay = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Unlock") float UnlockCommunityGoodwill = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rules") bool OffRoadAllowed = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rules") bool NightDrivesAllowed = false;
	/** Reserve zone: off-road only in LowUse, only to approach a big cat (MaraParkRules.h). None outside the reserve. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rules") EMaraReserveZone ReserveZone = EMaraReserveZone::None;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Area") FString Notes;
};

UENUM(BlueprintType)
enum class EMaraTerritoryKind : uint8
{
	Pride,
	Coalition,
	Solitary,
	Family,
	Clan,
	Pack,
	Herd,
	Pod
};

/** DT_Territories.csv - resident groups with a home range. Positions per day come from MaraTerritory.h. */
USTRUCT(BlueprintType)
struct FMaraTerritoryRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Territory") FText DisplayName;
	/** A DT_Fauna row name; its PeakHours decide when the group moves. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Territory") FName Species;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Territory") EMaraTerritoryKind Kind = EMaraTerritoryKind::Pride;
	/** Home-range centre in km on the 9x9 grid (X east, Y south from the top-left of tile x0_y0). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Range") float CenterXKm = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Range") float CenterYKm = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Range") float RadiusKm = 5.f;
	/** 0..1: how far the group goes out in its active hours (hippos 0.15: they stay by the water). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Range") float RoamScale = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Group") int32 GroupMin = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Group") int32 GroupMax = 1;
	/** Chance the group is in its range on a given day (wild dogs 0.08). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Group") float PresenceChance = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Kills") float KillChancePerDay = 0.f;
	/** Days the group stays on a kill, the kill day included. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Kills") int32 KillStayDays = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Territory") FString Notes;
};

UENUM(BlueprintType)
enum class EMaraWorldEventCategory : uint8
{
	Wildlife,
	Weather,
	Radio,
	Conservation,
	Community,
	Guests,
	Logistics
};

/** DT_WorldEvents.csv - random daily events. Rolled per day by MaraTerritory::EventsForDay. */
USTRUCT(BlueprintType)
struct FMaraWorldEventRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") EMaraWorldEventCategory Category = EMaraWorldEventCategory::Wildlife;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Chance") float BaseChancePerDay = 0.f;
	/** A DT_Seasonality row that scales the chance by date, or None for the same chance all year. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Chance") FName SeasonRow;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Chance") int32 MinRank = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Chance") int32 MinDay = 2;
	/** DT_Areas names joined by '|', or "Any". Only areas open to you count. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Where") FString Areas;
	/** Optional extra limit "c0-c1/r0-r1|..." (crossings only happen in Mara River cells). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Where") FString Cells;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "When") int32 StartHourMin = 8;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "When") int32 StartHourMax = 8;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "When") int32 DurationMin = 60;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "When") int32 CooldownDays = 0;
	/** Lower = more important; at most two events a day are kept. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") int32 Priority = 5;
	/** Community goodwill when you handle it well (CompleteWorldEvent). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") float GoodwillReward = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") FString Notes;
};

/** DT_EventEffects.csv - what each DT_WorldEvents row does to the world (row names match). See MaraEffects.h. */
USTRUCT(BlueprintType)
struct FMaraEventEffectRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Zone radius around the event's spot; 0 = the whole map. Full strength inside 80%, fading to the edge. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Zone") float RadiusKm = 0.f;
	/** After the event ends, closures and fault chance last this long (wet ground, a burnt patch). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Zone") int32 LingerMinutes = 0;
	/** "BlackCotton|MinorTrack|Drift|OffRoad" (any of them), or empty. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") FString ClosesSurfaces;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") float SpottingMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") float DriveSpeedMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") float FaultChanceMult = 1.f;
	/** DT_Fauna names joined by '|': spawners raise their density near the spot by (1 + AttractWeight). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") FString AttractSpecies;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") float AttractWeight = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") FString Notes;
};

/** DT_SpeciesVisuals: how a species looks in the world (row name = DT_Fauna name). Read by AMaraWildlifeSpawner. */
USTRUCT(BlueprintType)
struct FMaraSpeciesVisualRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Typical gap between animals in a group (m); the group's spread grows with sqrt(size). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Group") float SpacingM = 5.f;
	/** Walking pace of a Full-detail animal heading for its spot (m/s, real time). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Group") float WalkSpeedMps = 1.2f;
	/** Close up (< 300 m): a Blueprint with the skeletal mesh and its AnimBP. Empty = no Full detail yet. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual") TSoftClassPtr<AActor> FullActorClass;
	/** Out to 2 km: a static mesh with baked vertex animation (AnimToTexture), drawn as instances. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual") TSoftObjectPtr<UStaticMesh> MidMesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual") FString Notes;
};

/** DT_SpeciesBehaviour.csv - how each species moves and reacts (doc 15, written from this table). Speeds in m/s.
 *  Row name = DT_Fauna name. WalkMps must equal DT_SpeciesVisuals.WalkSpeedMps (checked by test_behaviour_sheets). */
USTRUCT(BlueprintType)
struct FMaraSpeciesBehaviourRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Skeleton family (mara/tools/blender/rig_families.json); its base clips are in DT_AnimClipSets. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Body") FName Family;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Body") float ShoulderHeight_m = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Body") float BodyLength_m = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Body") float Mass_kg = 50.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") float WalkMps = 1.2f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") float TrotMps = 3.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") float RunMps = 8.f;
	/** Short burst only (a hunt or an escape). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") float SprintMps = 12.f;
	/** 0 = doesn't fly. Perched fliers have all ground speeds at 0. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") float FlyMps = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Speed") FString Gaits;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Social") FName Social;
	/** Inside DT_Fauna.FlightDistanceVehicle_m. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reaction") EMaraAnimalReaction VehicleReaction = EMaraAnimalReaction::Watch;
	/** Inside DT_Fauna.AlertDistanceOnFoot_m. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Reaction") EMaraAnimalReaction FootReaction = EMaraAnimalReaction::Flee;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feeding") FName Diet;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feeding") FName HuntStyle;
	/** Signature clips on top of the family's base set. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation") FString SpecialClips;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Notes") FString Movement;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Notes") FString Reactions;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Notes") FString Feeding;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Notes") FString AnimatorNotes;
};

/** DT_AnimClipSets.csv - base animation clips per skeleton family (row name = family). Shared and retargeted. */
USTRUCT(BlueprintType)
struct FMaraAnimClipSetRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation") FString BaseClips;
	/** What video to feed the motion generator (doc 13 §15). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation") FString FootageForMoCap;
};

/** DT_RoomItems.csv - things you buy for your room with your salary (doc 14 §2). Ordered through the camp manager,
 *  delivered on the supply plane. Small perks only: never money, never a vehicle, never travel. */
USTRUCT(BlueprintType)
struct FMaraRoomItemRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") FText DisplayName;
	/** Look, Study, Comfort or Kit. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") FName Category;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") int32 PriceKES = 1000;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") int32 DeliveryDays = 4;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") EMaraRoomEffect EffectType = EMaraRoomEffect::None;
	/** Added up per effect type over the items you own (e.g. 0.05 = +5%). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Effect") float EffectValue = 0.f;
	/** Another item you must own first (empty = none). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") FName Requires;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item") FString Notes;
};

/** DT_GuestRequests.csv - what guests ask for (doc 16). Accepting is a promise: TrustBroken < TrustRefused <= 0. */
USTRUCT(BlueprintType)
struct FMaraGuestRequestRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FText Line;
	/** DT_GuestArchetypes rows, pipe-separated. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FString AskedBy;
	/** Dinner|Briefing|Drive|Midday. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FString AskedAt;
	/** Sighting, Experience or Comfort. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FName Kind;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FString TargetSpecies;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") int32 MinRank = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") bool ConservancyOnly = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trust") float TrustKept = 0.3f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trust") float TrustRefused = -0.05f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Trust") float TrustBroken = -0.3f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Request") FString Notes;
};

/** DT_LodgeIncidents.csv - wildlife at Ridge Camp, mostly on the askari walk (doc 14 §3, doc 16). */
USTRUCT(BlueprintType)
struct FMaraLodgeIncidentRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") FText DisplayName;
	/** A DT_LodgeSpaces area (Path, Boardwalk, HoneymoonTent, Tent, MainArea, Kitchen, ViewingDeck) or Anywhere. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") FName Place;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") FName Species;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") int32 StartHourMin = 20;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") int32 StartHourMax = 23;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") float BaseChancePerNight = 0.1f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") float Distance_m = 20.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Response") FName RightResponse;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Response") FName WrongResponse;
	/** 0..1, scaled by each guest's BaseFear: frightened guests mark the stay down. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guests") float Fear = 0.3f;
	/** 0..1: the story they'll tell at home, if it was handled well. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Guests") float Thrill = 0.5f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Incident") FString Notes;
};

UENUM(BlueprintType)
enum class EMaraMapPlaceKind : uint8
{
	Gate,
	Bridge,
	Crossing,
	Village,
	Landmark,
	Airstrip,
	Camp
};

/** DT_MapPlaces.csv - real places on the reserve map (OpenStreetMap, ODbL) plus Ridge Camp; made by
 *  mara/tools/map/make_map_data.py. Grid km: x east, y south from the top-left of grid cell (0,0). */
USTRUCT(BlueprintType)
struct FMaraMapPlaceRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") EMaraMapPlaceKind Kind = EMaraMapPlaceKind::Landmark;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") double Lon = 0.0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") double Lat = 0.0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") float GridXKm = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") float GridYKm = 0.f;
	/** True where the spot is an estimate (the wildebeest crossings). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") bool Approximate = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FString Source;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FString Notes;
};

UENUM(BlueprintType)
enum class EMaraMapRouteKind : uint8
{
	Road,
	Track,
	River,
	Boundary
};

/** DT_MapRoutes.csv - main roads, rivers and the reserve boundary as polylines in grid km ("x:y|x:y|..."). */
USTRUCT(BlueprintType)
struct FMaraMapRouteRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") EMaraMapRouteKind Kind = EMaraMapRouteKind::Road;
	/** Graded road: 50 km/h limit; everything else 30 (MaraVehicle.h). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") bool Graded = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FString PointsKm;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FString Source;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Map") FString Notes;
};

/** Radio channels (doc 07 §3). Order matches radio_lines.CHANNELS. */
UENUM(BlueprintType)
enum class EMaraRadioChannel : uint8
{
	Camp,
	ConservancyGuides,
	ReserveShared,
	Emergency
};

/** What makes someone talk on the radio. Order matches radio_lines.TRIGGERS and MaraRadioLines::ETrigger. */
UENUM(BlueprintType)
enum class EMaraRadioTrigger : uint8
{
	CurfewWarning,
	AfterCurfew,
	OffRoad,
	TooCloseToCat,
	SightingFull,
	Overstayed,
	Speeding,
	ClosedArea,
	FineIssued,
	RadioNearWildlife,
	SightingShared,
	SightingAskedFor,
	SightingOver,
	CrossingBuilding,
	CrossingOn,
	VehicleStuck,
	Breakdown,
	GuestHurt,
	CampCheckIn,
	CampRequest
};

/** DT_RadioLines.csv - what rangers, other guides, the head guide and the camp manager say on the radio. Tokens in
 *  Line: {Player} {Species} {Place} {Minutes} {Fine} {Code}. Speaker: Ranger, HeadGuide, CampManager, RivalGuide. */
USTRUCT(BlueprintType)
struct FMaraRadioLineRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") EMaraRadioTrigger Trigger = EMaraRadioTrigger::CampCheckIn;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") FName Speaker;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") EMaraRadioChannel Channel = EMaraRadioChannel::Camp;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") FName Language;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") FText Line;
	/** Relative chance among the lines for the same trigger. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") float Weight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio") FString Notes;
};
