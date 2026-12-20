// MARA - open-world state that lives across days and is written to the save game every night.
#pragma once

#include "CoreMinimal.h"
#include "MaraWorldTypes.generated.h"

UENUM(BlueprintType)
enum class EMaraActivity : uint8
{
	Drive,  // in the vehicle
	Foot,   // on foot outside camp
	Camp    // around camp (the clock runs at 6x everywhere: a game hour is 10 real minutes; fatigue differs)
};

UENUM(BlueprintType)
enum class EMaraAreaStatus : uint8
{
	Open,
	Closed,  // exists but not unlocked for you yet: radio warning, then a fine
	OffMap
};

/** What a room item does (DT_RoomItems.EffectType, doc 14 §2). */
UENUM(BlueprintType)
enum class EMaraRoomEffect : uint8
{
	None,
	StudySpeed,
	SleepRecovery,
	SpottingRange,
	PhotoQuality
};

USTRUCT(BlueprintType)
struct FMaraWorldState
{
	GENERATED_BODY()

	/** False during the Crossing Day mission; true from the debrief on (Shiv: open world after the first mission). */
	UPROPERTY(SaveGame, BlueprintReadOnly) bool bOpenWorld = false;

	/** Day 1 = Crossing Day. Only sleeping advances it. */
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DayIndex = 1;
	/** Minutes since 00:00 of the day you woke on; above 1440 after midnight. */
	UPROPERTY(SaveGame, BlueprintReadOnly) float Minute = 330.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) float Fatigue = 0.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) EMaraActivity Activity = EMaraActivity::Camp;

	// Career and money (salary is the only income).
	UPROPERTY(SaveGame, BlueprintReadOnly) FName Grade = TEXT("Spotter");
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 RaiseSteps = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DaysInGrade = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 MoneyKES = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 FinesThisMonthKES = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 CarriedFinesKES = 0;
	/** Share of each payslip (after living costs) sent home to your family: your choice, 0..100. */
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 FamilySharePct = 25;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 SentHomeTotalKES = 0;

	// Your room (doc 14 §2): items you own, and items on order with the day they arrive on the supply plane.
	UPROPERTY(SaveGame, BlueprintReadOnly) TArray<FName> RoomItems;
	UPROPERTY(SaveGame, BlueprintReadOnly) TMap<FName, int32> RoomItemsOnOrder;

	// Performance (feeds raises and exams; guests never pay you directly).
	UPROPERTY(SaveGame, BlueprintReadOnly) float StarsSumInGrade = 0.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DrivesInGrade = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 SeriousBreachesInGrade = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) float StarsSumThisYear = 0.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DrivesThisYear = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 SeriousBreachesThisYear = 0;

	UPROPERTY(SaveGame, BlueprintReadOnly) float CommunityGoodwill = 0.1f;

	/** Picked once per career. Resident animals and the day's events are pure functions of (seed, day, minute)
	 *  (MaraTerritory.h), so nothing else about them needs saving. Stored as int32; used as uint32. */
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 WorldSeed = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) TArray<FName> OpenAreas;

	/** Wildlife memory of disturbance (from UMaraDriveSubsystem), kept between sessions. */
	UPROPERTY(SaveGame, BlueprintReadOnly) TMap<FName, float> Habituation;
};
