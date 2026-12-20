// MARA - the open world after Crossing Day: clock, sleep, fatigue, salary, career, areas, save.
//
// Shiv's rules, enforced here:
//   * the day only ends when you sleep (TryGoToBed from 20:00 in a bed, or you collapse at 02:00);
//   * money only comes as a monthly salary, paid when you sleep on the last day of the month (fines come off it);
//   * areas unlock over time (grade, days worked, community goodwill: DT_Areas);
//   * one vehicle (nothing here ever grants another).
// All maths is in MaraWorld.h, tested against mara/sim/world_sim.py. This class keeps state, reads DataTables,
// broadcasts events and saves. It lives on the GameInstance so it survives level and World Partition streaming.
//
// Not compiled yet (no .uproject in this repo). Uses only Core/Engine APIs.

#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "MaraWorldTypes.h"
#include "MaraWorldSubsystem.generated.h"

class UDataTable;
struct FMaraCareerRow;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FMaraOnNewDay, int32, DayIndex, bool, bMissedMorning);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FMaraOnPayday, int32, NetPayKES, int32, FinesDeductedKES);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnAreaEvent, FName, Area);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnHour, int32, ClockHour);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FMaraOnSimpleEvent);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnPromoted, FName, NewGrade);

UCLASS()
class MARACORE_API UMaraWorldSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	// ---- career start / continue ----
	/** Fresh career at day 1, 05:30 (Crossing Day morning). Does not save until the first sleep. */
	UFUNCTION(BlueprintCallable, Category = "MARA|World")
	void NewCareer();

	/** Loads the save slot. Returns false (and starts a new career) if there is none. */
	UFUNCTION(BlueprintCallable, Category = "MARA|World")
	bool ContinueCareer();

	/** Call at the end of the Crossing Day debrief: the rest of day 1 is free roam; sleep to start day 2. */
	UFUNCTION(BlueprintCallable, Category = "MARA|World")
	void BeginOpenWorld();

	// ---- clock ----
	/** The clock runs only while this is true (stop it for cutscenes and menus). Pausing the game also stops it. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	void SetClockRunning(bool bRunning) { bClockRunning = bRunning; }

	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	void SetActivity(EMaraActivity NewActivity) { State.Activity = NewActivity; }

	/** Skip time (tyre change, workshop job, waiting at a crossing). Fatigue accrues as for the current activity. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	void AdvanceMinutes(float GameMinutes);

	/** Ends the day if it's 20:00 or later and you're at a bed (tent, fly-camp). Returns false otherwise. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	bool TryGoToBed(bool bInBedPlace);

	/** Midday rest: lowers fatigue, uses time, never ends the day. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	void Nap(float GameMinutes);

	/** Doc 14 §3: lie down on your own bed between 11:00 and 15:00 and wake at 15:15 for tea. Doesn't end the day or
	 *  save. Returns false outside the window or away from your bed. A radio call or incident can call WakeFromNap. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Time")
	bool TakeMiddayNap(bool bInOwnBed);

	UFUNCTION(BlueprintPure, Category = "MARA|Time")
	bool CanTakeMiddayNap(bool bInOwnBed) const;

	UFUNCTION(BlueprintPure, Category = "MARA|Time")
	float GetClockHour() const;

	/** Calendar month (1..12) and day of month for the current moment (after midnight it's already the next date). */
	UFUNCTION(BlueprintPure, Category = "MARA|Time")
	void GetDate(int32& OutMonth, int32& OutDayOfMonth, int32& OutDayOfYear) const;

	UFUNCTION(BlueprintPure, Category = "MARA|Time")
	float GetSpottingMultiplier() const;

	/** Rotation for the sun's DirectionalLight (Landscape X east, Y south). Below the horizon: pitch > 0. */
	UFUNCTION(BlueprintPure, Category = "MARA|Time")
	FRotator GetSunLightRotation(float& OutElevationDeg) const;

	// ---- career, performance, money ----
	/** After each game drive: the average stars of your guests (feeds raises and exams, never pays you). */
	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void RecordDrive(float AverageStars);

	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void RecordSeriousBreach();

	/** Fines are taken off the next salary. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void AddFine(int32 AmountKES);

	/** A park-rule breach (off-road in the reserve, too close, blocking a crossing...): 10,000 KES off the next pay. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void FineParkRuleBreach();

	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void AddCommunityGoodwill(float Delta);

	UFUNCTION(BlueprintPure, Category = "MARA|Career")
	bool CanSitNextExam(FName& OutNextGrade) const;

	/** Result of the written + practical exam (the exam itself is gameplay). Promotes on a pass. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	bool SubmitExamResult(bool bPassed);

	UFUNCTION(BlueprintPure, Category = "MARA|Career")
	int32 GetCurrentMonthlySalary() const;

	/** Share of each payslip (after living costs) that goes home to your family, 0..100 (a life-sim choice). */
	UFUNCTION(BlueprintCallable, Category = "MARA|Career")
	void SetFamilySharePct(int32 Pct);

	// ---- your room (doc 14 §2) ----
	/** Order an item through the camp manager: pays now, arrives on the supply plane after DeliveryDays.
	 *  False if unknown, already owned or on order, its required item isn't owned, or you can't afford it. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Room")
	bool OrderRoomItem(FName Item);

	UFUNCTION(BlueprintPure, Category = "MARA|Room")
	bool OwnsRoomItem(FName Item) const { return State.RoomItems.Contains(Item); }

	/** Sum of EffectValue over the items you own for one effect (e.g. StudySpeed 0.10 = study 10% faster). */
	UFUNCTION(BlueprintPure, Category = "MARA|Room")
	float GetRoomEffect(EMaraRoomEffect Effect) const;

	/** 0 = Spotter ... 4 = Head guide (DT_Career.Rank of your grade). */
	UFUNCTION(BlueprintPure, Category = "MARA|Career")
	int32 GetCurrentRank() const;

	// ---- areas ----
	UFUNCTION(BlueprintPure, Category = "MARA|Areas")
	bool GetCellAtWorldLocation(const FVector& WorldLocation, int32& OutCol, int32& OutRow) const;

	/** World position -> km in the grid frame (X east, Y south, origin = top-left of tile x0_y0). Z is dropped. */
	UFUNCTION(BlueprintPure, Category = "MARA|Areas")
	static FVector2D WorldToGridKm(const FVector& WorldLocation);

	/** Grid km -> world position at the Landscape actor's Z = 0 (trace down to find the ground). */
	UFUNCTION(BlueprintPure, Category = "MARA|Areas")
	static FVector GridKmToWorld(const FVector2D& GridKm);

	UFUNCTION(BlueprintPure, Category = "MARA|Areas")
	EMaraAreaStatus GetAreaStatusAt(const FVector& WorldLocation, FName& OutArea) const;

	/** Call from the player pawn every second or so. Fires OnEnteredClosedArea / OnLeftMap on transitions. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Areas")
	void UpdatePlayerLocation(const FVector& WorldLocation);

	// ---- wildlife over days ----
	/** 0..1 how much of the migration is in this grid row today (herds arrive from the south). */
	UFUNCTION(BlueprintPure, Category = "MARA|Ecology")
	float GetMigrationPresence(int32 GridRow) const;

	// ---- save ----
	UFUNCTION(BlueprintCallable, Category = "MARA|World")
	bool SaveNow();

	UFUNCTION(BlueprintPure, Category = "MARA|World")
	const FMaraWorldState& GetState() const { return State; }

	// ---- events ----
	UPROPERTY(BlueprintAssignable) FMaraOnNewDay OnNewDay;
	UPROPERTY(BlueprintAssignable) FMaraOnPayday OnPayday;
	UPROPERTY(BlueprintAssignable) FMaraOnAreaEvent OnAreaUnlocked;
	UPROPERTY(BlueprintAssignable) FMaraOnAreaEvent OnEnteredClosedArea;
	UPROPERTY(BlueprintAssignable) FMaraOnSimpleEvent OnLeftMap;
	UPROPERTY(BlueprintAssignable) FMaraOnHour OnHour;
	/** 23:00 reached: the HUD and Saitoti start nagging you to go to bed. */
	UPROPERTY(BlueprintAssignable) FMaraOnSimpleEvent OnLateNight;
	/** You stayed up until 02:00 or ran out of energy: you fall asleep where you are and miss the morning. */
	UPROPERTY(BlueprintAssignable) FMaraOnSimpleEvent OnCollapsed;
	UPROPERTY(BlueprintAssignable) FMaraOnPromoted OnPromoted;
	/** The supply plane brought something you ordered. */
	UPROPERTY(BlueprintAssignable) FMaraOnAreaEvent OnRoomItemDelivered;

private:
	bool Tick(float DeltaSeconds);
	void EndDay(bool bCollapsed);
	void RefreshAreas(bool bBroadcast);
	void BuildCellIndex();
	const FMaraCareerRow* FindGrade(FName Grade) const;
	FName NextGrade(int32& OutRank) const;
	void PullHabituation();
	void PushHabituation() const;
	void DeliverRoomItems();

	UPROPERTY(Transient) TObjectPtr<UDataTable> CareerTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> AreaTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> SeasonTable;
	UPROPERTY(Transient) TObjectPtr<UDataTable> RoomItemTable;

	UPROPERTY() FMaraWorldState State;

	/** (col,row) -> area name, built from DT_Areas.Cells. */
	TMap<FIntPoint, FName> CellToArea;

	FTSTicker::FDelegateHandle TickHandle;
	bool bClockRunning = false;
	bool bLateNotified = false;
	FName LastPlayerArea;
	bool bLastPlayerOnMap = true;
};
