#include "MaraWorldSubsystem.h"

#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Guid.h"
#include "MaraDataRows.h"
#include "MaraDriveSubsystem.h"
#include "MaraSaveGame.h"
#include "MaraSettings.h"
#include "MaraWorld.h"

DEFINE_LOG_CATEGORY_STATIC(LogMaraWorld, Log, All);

namespace
{
	MaraWorld::EActivity ToCore(EMaraActivity A)
	{
		switch (A)
		{
		case EMaraActivity::Drive: return MaraWorld::EActivity::Drive;
		case EMaraActivity::Foot: return MaraWorld::EActivity::Foot;
		default: return MaraWorld::EActivity::Camp;
		}
	}

	/** "c0-c1/r0-r1|..." -> cells. Malformed rectangles are skipped with a warning. */
	void ParseCells(const FString& Spec, TArray<FIntPoint>& Out)
	{
		TArray<FString> Rects;
		Spec.ParseIntoArray(Rects, TEXT("|"));
		for (const FString& Rect : Rects)
		{
			FString Cols, Rows, C0, C1, R0, R1;
			if (!Rect.Split(TEXT("/"), &Cols, &Rows) || !Cols.Split(TEXT("-"), &C0, &C1) ||
			    !Rows.Split(TEXT("-"), &R0, &R1))
			{
				UE_LOG(LogMaraWorld, Warning, TEXT("Bad cell rectangle '%s'"), *Rect);
				continue;
			}
			for (int32 C = FCString::Atoi(*C0); C <= FCString::Atoi(*C1); ++C)
			{
				for (int32 R = FCString::Atoi(*R0); R <= FCString::Atoi(*R1); ++R)
				{
					Out.Add(FIntPoint(C, R));
				}
			}
		}
	}
}

void UMaraWorldSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	const UMaraSettings* S = UMaraSettings::Get();
	CareerTable = S->Career.LoadSynchronous();
	AreaTable = S->Areas.LoadSynchronous();
	SeasonTable = S->Seasonality.LoadSynchronous();
	RoomItemTable = S->RoomItems.LoadSynchronous();
	if (!CareerTable || !AreaTable)
	{
		UE_LOG(LogMaraWorld, Warning, TEXT("MARA Career/Areas DataTables not set: Project Settings -> Game -> MARA"));
	}
	BuildCellIndex();
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UMaraWorldSubsystem::Tick));
}

void UMaraWorldSubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	Super::Deinitialize();
}

void UMaraWorldSubsystem::NewCareer()
{
	const UMaraSettings* S = UMaraSettings::Get();
	State = FMaraWorldState();
	State.Grade = S->StartGrade;
	State.CommunityGoodwill = S->StartCommunityGoodwill;
	State.WorldSeed = static_cast<int32>(FGuid::NewGuid().A);  // a new world for each career
	RefreshAreas(false);
	bLateNotified = false;
	bClockRunning = true;
}

bool UMaraWorldSubsystem::ContinueCareer()
{
	const FString& Slot = UMaraSettings::Get()->SaveSlot;
	if (!UGameplayStatics::DoesSaveGameExist(Slot, 0))
	{
		NewCareer();
		return false;
	}
	const UMaraSaveGame* Save = Cast<UMaraSaveGame>(UGameplayStatics::LoadGameFromSlot(Slot, 0));
	if (!Save)
	{
		UE_LOG(LogMaraWorld, Warning, TEXT("Save slot %s could not be read; starting a new career"), *Slot);
		NewCareer();
		return false;
	}
	State = Save->State;
	if (State.WorldSeed == 0)
	{
		State.WorldSeed = static_cast<int32>(FGuid::NewGuid().A);  // saves from before territories existed
	}
	RefreshAreas(false);
	PushHabituation();
	bLateNotified = State.Minute >= MaraWorld::LateMinute;
	bClockRunning = true;
	return true;
}

void UMaraWorldSubsystem::BeginOpenWorld()
{
	State.bOpenWorld = true;
	RefreshAreas(true);
}

bool UMaraWorldSubsystem::Tick(float DeltaSeconds)
{
	if (!bClockRunning)
	{
		return true;
	}
	const UGameInstance* GI = GetGameInstance();
	const UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (!World || World->IsPaused())
	{
		return true;
	}
	const double Scale = MaraWorld::TimeScale(ToCore(State.Activity), UMaraSettings::Get()->RealMinutesPerGameDay);
	AdvanceMinutes(DeltaSeconds / 60.f * (float)Scale);
	return true;
}

void UMaraWorldSubsystem::AdvanceMinutes(float GameMinutes)
{
	if (GameMinutes <= 0.f)
	{
		return;
	}
	const int32 HourBefore = FMath::FloorToInt(State.Minute / 60.f);
	State.Fatigue = (float)MaraWorld::FatigueAfterAwake(State.Fatigue, GameMinutes, ToCore(State.Activity));
	State.Minute += GameMinutes;
	const int32 HourAfter = FMath::FloorToInt(State.Minute / 60.f);
	for (int32 H = HourBefore + 1; H <= HourAfter; ++H)
	{
		OnHour.Broadcast(H % 24);
	}
	if (!bLateNotified && State.Minute >= MaraWorld::LateMinute)
	{
		bLateNotified = true;
		OnLateNight.Broadcast();
	}
	if (MaraWorld::ShouldCollapse(State.Minute, State.Fatigue))
	{
		OnCollapsed.Broadcast();
		EndDay(true);
	}
}

bool UMaraWorldSubsystem::TryGoToBed(bool bInBedPlace)
{
	if (!MaraWorld::CanGoToBed(State.Minute, bInBedPlace))
	{
		return false;
	}
	EndDay(false);
	return true;
}

void UMaraWorldSubsystem::Nap(float GameMinutes)
{
	// Time passes but no fatigue is added while asleep.
	State.Fatigue = (float)MaraWorld::Nap(State.Fatigue, GameMinutes);
	State.Minute += FMath::Max(0.f, GameMinutes);
	if (MaraWorld::ShouldCollapse(State.Minute, State.Fatigue))
	{
		OnCollapsed.Broadcast();
		EndDay(true);
	}
}

bool UMaraWorldSubsystem::CanTakeMiddayNap(bool bInOwnBed) const
{
	return MaraWorld::CanNap(State.Minute, bInOwnBed);
}

bool UMaraWorldSubsystem::TakeMiddayNap(bool bInOwnBed)
{
	if (!CanTakeMiddayNap(bInOwnBed))
	{
		return false;
	}
	// The world keeps going while you sleep: the caller fades out, the clock jumps, schedules catch up.
	Nap((float)MaraWorld::NapMinutesUntilTea(State.Minute));
	return true;
}

void UMaraWorldSubsystem::SetFamilySharePct(int32 Pct)
{
	State.FamilySharePct = FMath::Clamp(Pct, 0, 100);
}

bool UMaraWorldSubsystem::OrderRoomItem(FName Item)
{
	const FMaraRoomItemRow* Row = RoomItemTable ? RoomItemTable->FindRow<FMaraRoomItemRow>(Item, TEXT("MaraRoom")) : nullptr;
	if (!Row || State.RoomItems.Contains(Item) || State.RoomItemsOnOrder.Contains(Item))
	{
		return false;
	}
	if (!Row->Requires.IsNone() && !State.RoomItems.Contains(Row->Requires))
	{
		return false;
	}
	if (State.MoneyKES < Row->PriceKES)
	{
		return false;  // salary is the only money: no credit
	}
	State.MoneyKES -= Row->PriceKES;
	State.RoomItemsOnOrder.Add(Item, State.DayIndex + FMath::Max(1, Row->DeliveryDays));
	return true;
}

float UMaraWorldSubsystem::GetRoomEffect(EMaraRoomEffect Effect) const
{
	float Sum = 0.f;
	if (!RoomItemTable || Effect == EMaraRoomEffect::None)
	{
		return Sum;
	}
	for (const FName& Item : State.RoomItems)
	{
		if (const FMaraRoomItemRow* Row = RoomItemTable->FindRow<FMaraRoomItemRow>(Item, TEXT("MaraRoom")))
		{
			if (Row->EffectType == Effect)
			{
				Sum += Row->EffectValue;
			}
		}
	}
	return Sum;
}

void UMaraWorldSubsystem::DeliverRoomItems()
{
	TArray<FName> Arrived;
	for (const TPair<FName, int32>& Pair : State.RoomItemsOnOrder)
	{
		if (Pair.Value <= State.DayIndex)
		{
			Arrived.Add(Pair.Key);
		}
	}
	for (const FName& Item : Arrived)
	{
		State.RoomItemsOnOrder.Remove(Item);
		State.RoomItems.AddUnique(Item);
		OnRoomItemDelivered.Broadcast(Item);
	}
}

void UMaraWorldSubsystem::EndDay(bool bCollapsed)
{
	// 1. Payday: salary is the only money; fines come off it.
	if (MaraWorld::IsPayday(State.DayIndex))
	{
		const int32 Salary = GetCurrentMonthlySalary();
		const MaraWorld::FPayslip Slip = MaraWorld::Payslip(Salary, State.FinesThisMonthKES, State.CarriedFinesKES);
		const int32 Deducted = Salary - Slip.NetPayKES;
		// Living costs and the family's share come off first (doc 14 §2); the rest is yours.
		const MaraWorld::FSpending Split = MaraWorld::SpendingMoney(Slip.NetPayKES, State.FamilySharePct);
		State.SentHomeTotalKES += Split.SentHomeKES;
		State.MoneyKES += Split.KeptKES;
		State.CarriedFinesKES = Slip.FinesCarriedKES;
		State.FinesThisMonthKES = 0;
		OnPayday.Broadcast(Slip.NetPayKES, Deducted);
	}

	// 2. Sleep.
	const MaraWorld::FSleepResult Slept = MaraWorld::Sleep(State.Minute, State.Fatigue, bCollapsed);
	State.Minute = (float)Slept.WakeMinute;
	State.Fatigue = (float)Slept.FatigueAfter;
	State.DayIndex += 1;
	State.DaysInGrade += 1;
	DeliverRoomItems();
	bLateNotified = false;

	// 3. Yearly raise at each anniversary in the grade.
	if (State.DaysInGrade > 0 && State.DaysInGrade % 365 == 0)
	{
		const float Avg = State.DrivesThisYear > 0 ? State.StarsSumThisYear / State.DrivesThisYear : 0.f;
		if (MaraWorld::RaiseEarned(Avg, State.SeriousBreachesThisYear))
		{
			State.RaiseSteps += 1;
		}
		State.StarsSumThisYear = 0.f;
		State.DrivesThisYear = 0;
		State.SeriousBreachesThisYear = 0;
	}

	// 4. New areas, then save (sleeping is the save point).
	RefreshAreas(true);
	PullHabituation();
	SaveNow();
	OnNewDay.Broadcast(State.DayIndex, Slept.bMissedMorning);
}

float UMaraWorldSubsystem::GetClockHour() const
{
	return FMath::Fmod(State.Minute / 60.f, 24.f);
}

void UMaraWorldSubsystem::GetDate(int32& OutMonth, int32& OutDayOfMonth, int32& OutDayOfYear) const
{
	const int32 Day = State.DayIndex + (State.Minute >= 1440.f ? 1 : 0);
	const MaraWorld::FDate D = MaraWorld::DateFromDay(Day);
	OutMonth = D.Month;
	OutDayOfMonth = D.DayOfMonth;
	OutDayOfYear = D.DayOfYear;
}

float UMaraWorldSubsystem::GetSpottingMultiplier() const
{
	return (float)MaraWorld::SpottingMult(State.Fatigue);
}

FRotator UMaraWorldSubsystem::GetSunLightRotation(float& OutElevationDeg) const
{
	int32 Month, Dom, Doy;
	GetDate(Month, Dom, Doy);
	double El, Az, Pitch, Yaw;
	MaraWorld::SunPosition(Doy, GetClockHour(), El, Az);
	MaraWorld::SunLightRotation(El, Az, Pitch, Yaw);
	OutElevationDeg = (float)El;
	return FRotator((float)Pitch, (float)Yaw, 0.f);
}

void UMaraWorldSubsystem::RecordDrive(float AverageStars)
{
	State.StarsSumInGrade += AverageStars;
	State.DrivesInGrade += 1;
	State.StarsSumThisYear += AverageStars;
	State.DrivesThisYear += 1;
}

void UMaraWorldSubsystem::RecordSeriousBreach()
{
	State.SeriousBreachesInGrade += 1;
	State.SeriousBreachesThisYear += 1;
}

void UMaraWorldSubsystem::AddFine(int32 AmountKES)
{
	State.FinesThisMonthKES += FMath::Max(0, AmountKES);
}

void UMaraWorldSubsystem::FineParkRuleBreach()
{
	AddFine(MaraWorld::ParkRuleFineKES);
}

void UMaraWorldSubsystem::AddCommunityGoodwill(float Delta)
{
	State.CommunityGoodwill = FMath::Clamp(State.CommunityGoodwill + Delta, 0.f, 1.f);
	RefreshAreas(true);
}

const FMaraCareerRow* UMaraWorldSubsystem::FindGrade(FName Grade) const
{
	return CareerTable ? CareerTable->FindRow<FMaraCareerRow>(Grade, TEXT("MaraWorld")) : nullptr;
}

FName UMaraWorldSubsystem::NextGrade(int32& OutRank) const
{
	const FMaraCareerRow* Cur = FindGrade(State.Grade);
	OutRank = -1;
	if (!Cur || !CareerTable)
	{
		return NAME_None;
	}
	FName Best = NAME_None;
	CareerTable->ForeachRow<FMaraCareerRow>(TEXT("MaraWorld"), [&](const FName& Key, const FMaraCareerRow& Row)
	{
		if (Row.Rank == Cur->Rank + 1)
		{
			Best = Key;
			OutRank = Row.Rank;
		}
	});
	return Best;
}

bool UMaraWorldSubsystem::CanSitNextExam(FName& OutNextGrade) const
{
	int32 Rank;
	OutNextGrade = NextGrade(Rank);
	const FMaraCareerRow* Next = OutNextGrade.IsNone() ? nullptr : FindGrade(OutNextGrade);
	if (!Next)
	{
		return false;
	}
	const double Avg = State.DrivesInGrade > 0 ? State.StarsSumInGrade / State.DrivesInGrade : 0.0;
	return MaraWorld::CanSitExam(State.DaysInGrade, Avg, State.SeriousBreachesInGrade, Next->ExamMinDaysInGrade,
	                             Next->ExamMinAvgStars, Next->ExamMaxSeriousBreaches);
}

bool UMaraWorldSubsystem::SubmitExamResult(bool bPassed)
{
	FName Next;
	if (!bPassed || !CanSitNextExam(Next))
	{
		return false;
	}
	State.Grade = Next;
	State.RaiseSteps = 0;
	State.DaysInGrade = 0;
	State.StarsSumInGrade = 0.f;
	State.DrivesInGrade = 0;
	State.SeriousBreachesInGrade = 0;
	RefreshAreas(true);
	OnPromoted.Broadcast(Next);
	return true;
}

int32 UMaraWorldSubsystem::GetCurrentMonthlySalary() const
{
	const FMaraCareerRow* Row = FindGrade(State.Grade);
	return Row ? MaraWorld::MonthlySalary(Row->MonthlySalaryKES, Row->YearlyRaisePct, State.RaiseSteps,
	                                      Row->MaxRaiseSteps)
	           : 0;
}

void UMaraWorldSubsystem::BuildCellIndex()
{
	CellToArea.Reset();
	if (!AreaTable)
	{
		return;
	}
	AreaTable->ForeachRow<FMaraAreaRow>(TEXT("MaraWorld"), [&](const FName& Key, const FMaraAreaRow& Row)
	{
		TArray<FIntPoint> Cells;
		ParseCells(Row.Cells, Cells);
		for (const FIntPoint& C : Cells)
		{
			if (const FName* Existing = CellToArea.Find(C))
			{
				UE_LOG(LogMaraWorld, Warning, TEXT("Cell %d,%d is in both %s and %s"), C.X, C.Y,
				       *Existing->ToString(), *Key.ToString());
			}
			CellToArea.Add(C, Key);
		}
	});
}

void UMaraWorldSubsystem::RefreshAreas(bool bBroadcast)
{
	if (!AreaTable)
	{
		return;
	}
	const FMaraCareerRow* Grade = FindGrade(State.Grade);
	const int32 Rank = Grade ? Grade->Rank : 0;
	AreaTable->ForeachRow<FMaraAreaRow>(TEXT("MaraWorld"), [&](const FName& Key, const FMaraAreaRow& Row)
	{
		if (State.OpenAreas.Contains(Key))
		{
			return;  // once open, an area stays open
		}
		if (MaraWorld::AreaOpen(Rank, State.DayIndex, State.CommunityGoodwill, Row.UnlockRank, Row.UnlockDay,
		                        Row.UnlockCommunityGoodwill))
		{
			State.OpenAreas.Add(Key);
			if (bBroadcast && State.bOpenWorld)
			{
				OnAreaUnlocked.Broadcast(Key);
			}
		}
	});
}

int32 UMaraWorldSubsystem::GetCurrentRank() const
{
	const FMaraCareerRow* Row = FindGrade(State.Grade);
	return Row ? Row->Rank : 0;
}

FVector2D UMaraWorldSubsystem::WorldToGridKm(const FVector& WorldLocation)
{
	const FVector Local = WorldLocation - UMaraSettings::Get()->LandscapeGridOrigin;
	return FVector2D(Local.X / 1e5, Local.Y / 1e5);
}

FVector UMaraWorldSubsystem::GridKmToWorld(const FVector2D& GridKm)
{
	return UMaraSettings::Get()->LandscapeGridOrigin + FVector(GridKm.X * 1e5, GridKm.Y * 1e5, 0.0);
}

bool UMaraWorldSubsystem::GetCellAtWorldLocation(const FVector& WorldLocation, int32& OutCol, int32& OutRow) const
{
	const FVector Local = WorldLocation - UMaraSettings::Get()->LandscapeGridOrigin;
	int Col = -1, Row = -1;
	const bool bOn = MaraWorld::CellFromLocalCm(Local.X, Local.Y, Col, Row);
	OutCol = Col;
	OutRow = Row;
	return bOn;
}

EMaraAreaStatus UMaraWorldSubsystem::GetAreaStatusAt(const FVector& WorldLocation, FName& OutArea) const
{
	OutArea = NAME_None;
	int32 Col, Row;
	if (!GetCellAtWorldLocation(WorldLocation, Col, Row))
	{
		return EMaraAreaStatus::OffMap;
	}
	if (const FName* Area = CellToArea.Find(FIntPoint(Col, Row)))
	{
		OutArea = *Area;
	}
	return State.OpenAreas.Contains(OutArea) ? EMaraAreaStatus::Open : EMaraAreaStatus::Closed;
}

void UMaraWorldSubsystem::UpdatePlayerLocation(const FVector& WorldLocation)
{
	if (!State.bOpenWorld)
	{
		return;  // Crossing Day is scripted: no area rules until the debrief
	}
	FName Area;
	const EMaraAreaStatus Status = GetAreaStatusAt(WorldLocation, Area);
	const bool bOnMap = Status != EMaraAreaStatus::OffMap;
	if (!bOnMap && bLastPlayerOnMap)
	{
		OnLeftMap.Broadcast();
	}
	if (Status == EMaraAreaStatus::Closed && Area != LastPlayerArea)
	{
		OnEnteredClosedArea.Broadcast(Area);
	}
	bLastPlayerOnMap = bOnMap;
	LastPlayerArea = Area;
}

float UMaraWorldSubsystem::GetMigrationPresence(int32 GridRow) const
{
	const FMaraSeasonalityRow* Mig = SeasonTable
		? SeasonTable->FindRow<FMaraSeasonalityRow>(TEXT("Migration"), TEXT("MaraWorld"))
		: nullptr;
	if (!Mig)
	{
		return 0.f;
	}
	double W[12];
	for (int32 M = 1; M <= 12; ++M)
	{
		W[M - 1] = Mig->ForMonth(M);
	}
	int32 Month, Dom, Doy;
	GetDate(Month, Dom, Doy);
	return (float)MaraWorld::MigrationPresence(Doy, GridRow, W);
}

void UMaraWorldSubsystem::PullHabituation()
{
	const UGameInstance* GI = GetGameInstance();
	const UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (const UMaraDriveSubsystem* Drive = World ? World->GetSubsystem<UMaraDriveSubsystem>() : nullptr)
	{
		State.Habituation = Drive->GetAllHabituation();
	}
}

void UMaraWorldSubsystem::PushHabituation() const
{
	const UGameInstance* GI = GetGameInstance();
	const UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (UMaraDriveSubsystem* Drive = World ? World->GetSubsystem<UMaraDriveSubsystem>() : nullptr)
	{
		Drive->SetAllHabituation(State.Habituation);
	}
}

bool UMaraWorldSubsystem::SaveNow()
{
	UMaraSaveGame* Save = Cast<UMaraSaveGame>(UGameplayStatics::CreateSaveGameObject(UMaraSaveGame::StaticClass()));
	if (!Save)
	{
		return false;
	}
	Save->State = State;
	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, UMaraSettings::Get()->SaveSlot, 0);
	if (!bOk)
	{
		UE_LOG(LogMaraWorld, Warning, TEXT("Saving the career failed"));
	}
	return bOk;
}
