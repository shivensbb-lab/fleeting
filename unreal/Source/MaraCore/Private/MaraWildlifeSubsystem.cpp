#include "MaraWildlifeSubsystem.h"

#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "MaraSettings.h"
#include "MaraWorldSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogMaraWildlife, Log, All);

namespace
{
	/** "c0-c1/r0-r1|..." -> cells (same format as DT_Areas.Cells). */
	std::vector<MaraTerritory::FCell> ParseCellSpec(const FString& Spec)
	{
		std::vector<MaraTerritory::FCell> Out;
		TArray<FString> Rects;
		Spec.ParseIntoArray(Rects, TEXT("|"));
		for (const FString& Rect : Rects)
		{
			FString Cols, Rows, C0, C1, R0, R1;
			if (!Rect.Split(TEXT("/"), &Cols, &Rows) || !Cols.Split(TEXT("-"), &C0, &C1) ||
			    !Rows.Split(TEXT("-"), &R0, &R1))
			{
				UE_LOG(LogMaraWildlife, Warning, TEXT("Bad cell rectangle '%s'"), *Rect);
				continue;
			}
			for (int32 C = FCString::Atoi(*C0); C <= FCString::Atoi(*C1); ++C)
			{
				for (int32 R = FCString::Atoi(*R0); R <= FCString::Atoi(*R1); ++R)
				{
					Out.push_back({C, R});
				}
			}
		}
		return Out;
	}

	EMaraResidentState ToState(MaraTerritory::EState S)
	{
		switch (S)
		{
		case MaraTerritory::EState::OnKill: return EMaraResidentState::OnKill;
		case MaraTerritory::EState::Active: return EMaraResidentState::Active;
		case MaraTerritory::EState::Resting: return EMaraResidentState::Resting;
		default: return EMaraResidentState::Absent;
		}
	}
}

void UMaraWildlifeSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Collection.InitializeDependency<UMaraWorldSubsystem>();
	Super::Initialize(Collection);
	BuildFromTables();
	// Twice a game minute is plenty at 6x (one game minute = 10 real seconds).
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(
		FTickerDelegate::CreateUObject(this, &UMaraWildlifeSubsystem::Tick), 1.0f);
}

void UMaraWildlifeSubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	Super::Deinitialize();
}

const UMaraWorldSubsystem* UMaraWildlifeSubsystem::WorldSys() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetSubsystem<UMaraWorldSubsystem>() : nullptr;
}

void UMaraWildlifeSubsystem::BuildFromTables()
{
	const UMaraSettings* S = UMaraSettings::Get();
	TerritoryTable = S->Territories.LoadSynchronous();
	EventTable = S->WorldEvents.LoadSynchronous();
	const UDataTable* FaunaTable = S->Fauna.LoadSynchronous();
	const UDataTable* SeasonTable = S->Seasonality.LoadSynchronous();
	const UDataTable* AreaTable = S->Areas.LoadSynchronous();

	// Areas, in table order (event rows refer to them by name).
	AreaNames.Reset();
	AreaCells.clear();
	if (AreaTable)
	{
		for (const FName& Name : AreaTable->GetRowNames())
		{
			const FMaraAreaRow* Row = AreaTable->FindRow<FMaraAreaRow>(Name, TEXT("MaraWildlife"));
			AreaNames.Add(Name);
			AreaCells.push_back(Row ? ParseCellSpec(Row->Cells) : std::vector<MaraTerritory::FCell>());
		}
	}

	// Territories.
	TerritoryNames.Reset();
	TerritorySpecies.Reset();
	TerritoryKinds.Reset();
	Territories.clear();
	if (TerritoryTable)
	{
		for (const FName& Name : TerritoryTable->GetRowNames())
		{
			const FMaraTerritoryRow* Row = TerritoryTable->FindRow<FMaraTerritoryRow>(Name, TEXT("MaraWildlife"));
			const FMaraFaunaRow* Fauna =
				(Row && FaunaTable) ? FaunaTable->FindRow<FMaraFaunaRow>(Row->Species, TEXT("MaraWildlife")) : nullptr;
			if (!Row || !Fauna)
			{
				UE_LOG(LogMaraWildlife, Warning, TEXT("Territory %s skipped (row or species missing)"), *Name.ToString());
				continue;
			}
			MaraTerritory::FTerritory T;
			T.Id = MaraTerritory::NameId(TCHAR_TO_ANSI(*Name.ToString()));
			T.Cx = Row->CenterXKm;
			T.Cy = Row->CenterYKm;
			T.Radius = FMath::Max(0.05f, Row->RadiusKm);
			T.Roam = Row->RoamScale;
			T.Presence = Row->PresenceChance;
			T.KillChance = Row->KillChancePerDay;
			T.KillStay = Row->KillStayDays;
			T.GroupMin = FMath::Max(1, Row->GroupMin);
			T.GroupMax = FMath::Max(T.GroupMin, Row->GroupMax);
			T.Peaks = MaraTerritory::ParsePeaks(TCHAR_TO_ANSI(*Fauna->PeakHours));
			Territories.push_back(T);
			TerritoryNames.Add(Name);
			TerritorySpecies.Add(Row->Species);
			TerritoryKinds.Add(Row->Kind);
		}
	}

	// Events.
	EventNames.Reset();
	EventCategories.Reset();
	EventGoodwill.Reset();
	Events.clear();
	if (EventTable)
	{
		for (const FName& Name : EventTable->GetRowNames())
		{
			const FMaraWorldEventRow* Row = EventTable->FindRow<FMaraWorldEventRow>(Name, TEXT("MaraWildlife"));
			if (!Row)
			{
				continue;
			}
			MaraTerritory::FEvent E;
			E.Name = TCHAR_TO_ANSI(*Name.ToString());
			E.Id = MaraTerritory::NameId(E.Name.c_str());
			E.Chance = Row->BaseChancePerDay;
			if (!Row->SeasonRow.IsNone())
			{
				const FMaraSeasonalityRow* Season =
					SeasonTable ? SeasonTable->FindRow<FMaraSeasonalityRow>(Row->SeasonRow, TEXT("MaraWildlife")) : nullptr;
				if (Season)
				{
					E.bHasSeason = true;
					for (int32 M = 1; M <= 12; ++M)
					{
						E.Season[M - 1] = Season->ForMonth(M);
					}
				}
				else
				{
					UE_LOG(LogMaraWildlife, Warning, TEXT("Event %s: season row %s not found; flat chance used"),
					       *Name.ToString(), *Row->SeasonRow.ToString());
				}
			}
			E.MinRank = Row->MinRank;
			E.MinDay = Row->MinDay;
			if (!Row->Areas.IsEmpty() && Row->Areas != TEXT("Any"))
			{
				TArray<FString> Names;
				Row->Areas.ParseIntoArray(Names, TEXT("|"));
				for (const FString& A : Names)
				{
					const int32 Index = AreaNames.IndexOfByKey(FName(*A));
					if (Index == INDEX_NONE)
					{
						UE_LOG(LogMaraWildlife, Warning, TEXT("Event %s: unknown area %s"), *Name.ToString(), *A);
						continue;
					}
					E.Areas.push_back(Index);
				}
			}
			E.Cells = ParseCellSpec(Row->Cells);
			E.H0 = Row->StartHourMin;
			E.H1 = FMath::Max(Row->StartHourMin, Row->StartHourMax);
			E.Duration = Row->DurationMin;
			E.Cooldown = Row->CooldownDays;
			E.Priority = Row->Priority;
			Events.push_back(E);
			EventNames.Add(Name);
			EventCategories.Add(Row->Category);
			EventGoodwill.Add(Row->GoodwillReward);
		}
	}
	// Effects, one per event (by row name).
	EffectTable = S->EventEffects.LoadSynchronous();
	EffectStorage.assign(Events.size(), MaraEffects::FEffectDef());
	EventEffects.assign(Events.size(), nullptr);
	for (int32 I = 0; I < EventNames.Num(); ++I)
	{
		const FMaraEventEffectRow* Row =
			EffectTable ? EffectTable->FindRow<FMaraEventEffectRow>(EventNames[I], TEXT("MaraWildlife"), false) : nullptr;
		if (!Row)
		{
			continue;
		}
		MaraEffects::FEffectDef& D = EffectStorage[I];
		D.RadiusKm = Row->RadiusKm;
		D.LingerMinutes = Row->LingerMinutes;
		D.ClosesMask = MaraEffects::ParseSurfaces(TCHAR_TO_ANSI(*Row->ClosesSurfaces));
		D.SpottingMult = Row->SpottingMult;
		D.DriveSpeedMult = Row->DriveSpeedMult;
		D.FaultChanceMult = Row->FaultChanceMult;
		TArray<FString> Species;
		Row->AttractSpecies.ParseIntoArray(Species, TEXT("|"));
		for (const FString& Sp : Species)
		{
			D.AttractSpecies.push_back(TCHAR_TO_ANSI(*Sp));
		}
		D.AttractWeight = Row->AttractWeight;
		EventEffects[I] = &EffectStorage[I];  // storage is sized once above, so the pointers stay valid
	}
	Zones.clear();

	UE_LOG(LogMaraWildlife, Log, TEXT("%d territories, %d world events, %d areas"), TerritoryNames.Num(),
	       EventNames.Num(), AreaNames.Num());
	TodayDay = -1;
}

FMaraResidentSighting UMaraWildlifeSubsystem::MakeSighting(int32 Index, uint32 Seed, int32 Day, double Minute,
                                                           const FVector2D& FromKm) const
{
	const MaraTerritory::FTerritory& T = Territories[Index];
	const MaraTerritory::FPos P = MaraTerritory::State(Seed, T, Day, Minute);
	FMaraResidentSighting Out;
	Out.Territory = TerritoryNames[Index];
	Out.Species = TerritorySpecies[Index];
	Out.Kind = TerritoryKinds[Index];
	Out.State = ToState(P.State);
	if (Out.State != EMaraResidentState::Absent)
	{
		Out.WorldLocation = UMaraWorldSubsystem::GridKmToWorld(FVector2D(P.X, P.Y));
		Out.DistanceM = (float)(FVector2D::Distance(FromKm, FVector2D(P.X, P.Y)) * 1000.0);
		Out.GroupSize = MaraTerritory::GroupSize(Seed, T, Day);
	}
	return Out;
}

TArray<FMaraResidentSighting> UMaraWildlifeSubsystem::GetResidentsNear(const FVector& WorldLocation,
                                                                       float RangeMeters) const
{
	TArray<FMaraResidentSighting> Out;
	const UMaraWorldSubsystem* W = WorldSys();
	if (!W)
	{
		return Out;
	}
	const FMaraWorldState& State = W->GetState();
	const FVector2D Here = UMaraWorldSubsystem::WorldToGridKm(WorldLocation);
	for (int32 I = 0; I < TerritoryNames.Num(); ++I)
	{
		FMaraResidentSighting S = MakeSighting(I, (uint32)State.WorldSeed, State.DayIndex, State.Minute, Here);
		if (S.State != EMaraResidentState::Absent && S.DistanceM <= RangeMeters)
		{
			Out.Add(S);
		}
	}
	Out.Sort([](const FMaraResidentSighting& A, const FMaraResidentSighting& B) {
		return A.DistanceM != B.DistanceM ? A.DistanceM < B.DistanceM : A.Territory.LexicalLess(B.Territory);
	});
	return Out;
}

bool UMaraWildlifeSubsystem::GetResident(FName Territory, FMaraResidentSighting& Out) const
{
	const UMaraWorldSubsystem* W = WorldSys();
	const int32 Index = TerritoryNames.IndexOfByKey(Territory);
	if (!W || Index == INDEX_NONE)
	{
		return false;
	}
	const FMaraWorldState& State = W->GetState();
	Out = MakeSighting(Index, (uint32)State.WorldSeed, State.DayIndex, State.Minute, FVector2D::ZeroVector);
	return Out.State != EMaraResidentState::Absent;
}

void UMaraWildlifeSubsystem::RefreshToday()
{
	const UMaraWorldSubsystem* W = WorldSys();
	if (!W)
	{
		return;
	}
	const FMaraWorldState& State = W->GetState();
	if (State.DayIndex == TodayDay && State.WorldSeed == TodaySeed && State.bOpenWorld == bTodayOpenWorld)
	{
		return;
	}
	TodayDay = State.DayIndex;
	TodaySeed = State.WorldSeed;
	bTodayOpenWorld = State.bOpenWorld;
	Today.Reset();
	if (!State.bOpenWorld)
	{
		return;  // Crossing Day is scripted
	}
	std::vector<bool> Open(AreaNames.Num(), false);
	for (int32 A = 0; A < AreaNames.Num(); ++A)
	{
		Open[A] = State.OpenAreas.Contains(AreaNames[A]);
	}
	const std::vector<MaraTerritory::FEventHit> Hits = MaraTerritory::EventsForDay(
		(uint32)State.WorldSeed, Events, State.DayIndex, W->GetCurrentRank(), Open, AreaCells);
	for (const MaraTerritory::FEventHit& H : Hits)
	{
		FMaraWorldEventInfo Info;
		Info.Event = EventNames[H.EventIndex];
		Info.Category = EventCategories[H.EventIndex];
		Info.StartMinute = H.StartMinute;
		Info.DurationMinutes = H.Duration;
		Info.Cell = FIntPoint(H.Col, H.Row);
		Info.WorldLocation = UMaraWorldSubsystem::GridKmToWorld(FVector2D(H.X, H.Y));
		Info.GoodwillReward = EventGoodwill[H.EventIndex];
		Today.Add(Info);
	}
}

TArray<FMaraWorldEventInfo> UMaraWildlifeSubsystem::GetTodaysEvents()
{
	RefreshToday();
	return Today;
}

bool UMaraWildlifeSubsystem::CompleteWorldEvent(FName Event, bool bHandledWell)
{
	RefreshToday();
	for (FMaraWorldEventInfo& Info : Today)
	{
		if (Info.Event == Event && Info.Phase != EMaraWorldEventPhase::Completed)
		{
			const bool bWasRunning = Info.Phase == EMaraWorldEventPhase::Running;
			Info.Phase = EMaraWorldEventPhase::Completed;
			if (bHandledWell && Info.GoodwillReward > 0.f)
			{
				const UGameInstance* GI = GetGameInstance();
				if (UMaraWorldSubsystem* W = GI ? GI->GetSubsystem<UMaraWorldSubsystem>() : nullptr)
				{
					W->AddCommunityGoodwill(Info.GoodwillReward);
				}
			}
			if (bWasRunning)
			{
				OnWorldEventEnded.Broadcast(Info);
			}
			return true;
		}
	}
	return false;
}

void UMaraWildlifeSubsystem::RefreshZones()
{
	Zones.clear();
	const UMaraWorldSubsystem* W = WorldSys();
	if (!W || !W->GetState().bOpenWorld)
	{
		return;
	}
	const FMaraWorldState& State = W->GetState();
	std::vector<bool> Open(AreaNames.Num(), false);
	for (int32 A = 0; A < AreaNames.Num(); ++A)
	{
		Open[A] = State.OpenAreas.Contains(AreaNames[A]);
	}
	Zones = MaraEffects::ActiveZones((uint32)State.WorldSeed, Events, EventEffects, State.DayIndex, State.Minute,
	                                 W->GetCurrentRank(), Open, AreaCells);
}

FMaraWorldEffects UMaraWildlifeSubsystem::GetEffectsAt(const FVector& WorldLocation) const
{
	FMaraWorldEffects Out;
	const FVector2D P = UMaraWorldSubsystem::WorldToGridKm(WorldLocation);
	const MaraEffects::FResult R = MaraEffects::EffectsAt(Zones, EventEffects, P.X, P.Y);
	Out.bBlackCottonClosed = (R.ClosedMask & MaraEffects::BlackCotton) != 0;
	Out.bMinorTracksClosed = (R.ClosedMask & MaraEffects::MinorTrack) != 0;
	Out.bDriftsClosed = (R.ClosedMask & MaraEffects::Drift) != 0;
	Out.bOffRoadClosed = (R.ClosedMask & MaraEffects::OffRoad) != 0;
	Out.SpottingMult = (float)R.SpottingMult;
	Out.DriveSpeedMult = (float)R.DriveSpeedMult;
	Out.FaultChanceMult = (float)R.FaultChanceMult;
	for (const auto& KV : R.Attract)
	{
		Out.Attraction.Add(FName(KV.first.c_str()), (float)KV.second);
	}
	return Out;
}

float UMaraWildlifeSubsystem::GetSpottingMultiplierAt(const FVector& WorldLocation) const
{
	const UMaraWorldSubsystem* W = WorldSys();
	const float Fatigue = W ? W->GetSpottingMultiplier() : 1.f;
	return Fatigue * GetEffectsAt(WorldLocation).SpottingMult;
}

bool UMaraWildlifeSubsystem::Tick(float DeltaSeconds)
{
	const UMaraWorldSubsystem* W = WorldSys();
	if (!W)
	{
		return true;
	}
	RefreshToday();
	RefreshZones();
	const float Minute = W->GetState().Minute;
	for (FMaraWorldEventInfo& Info : Today)
	{
		if (Info.Phase == EMaraWorldEventPhase::Upcoming && Minute >= Info.StartMinute)
		{
			Info.Phase = EMaraWorldEventPhase::Running;
			OnWorldEventStarted.Broadcast(Info);
		}
		if (Info.Phase == EMaraWorldEventPhase::Running && Minute >= Info.StartMinute + Info.DurationMinutes)
		{
			Info.Phase = EMaraWorldEventPhase::Finished;
			OnWorldEventEnded.Broadcast(Info);
		}
	}
	return true;
}
