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

	// Performance (feeds raises and exams; guests never pay you directly).
	UPROPERTY(SaveGame, BlueprintReadOnly) float StarsSumInGrade = 0.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DrivesInGrade = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 SeriousBreachesInGrade = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) float StarsSumThisYear = 0.f;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 DrivesThisYear = 0;
	UPROPERTY(SaveGame, BlueprintReadOnly) int32 SeriousBreachesThisYear = 0;

	UPROPERTY(SaveGame, BlueprintReadOnly) float CommunityGoodwill = 0.1f;
	UPROPERTY(SaveGame, BlueprintReadOnly) TArray<FName> OpenAreas;

	/** Wildlife memory of disturbance (from UMaraDriveSubsystem), kept between sessions. */
	UPROPERTY(SaveGame, BlueprintReadOnly) TMap<FName, float> Habituation;
};
