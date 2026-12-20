#include "MaraDriveSubsystem.h"

#include "Engine/DataTable.h"
#include "MaraDataRows.h"
#include "MaraParkRules.h"
#include "MaraScoring.h"
#include "MaraSettings.h"

DEFINE_LOG_CATEGORY_STATIC(LogMaraDrive, Log, All);

namespace
{
	constexpr float CloseDangerM = 15.f;

	bool IsInPeak(const FString& PeakHours, float Hour)
	{
		TArray<FString> Parts;
		PeakHours.ParseIntoArray(Parts, TEXT("|"));
		for (const FString& Part : Parts)
		{
			FString A, B;
			if (Part.Split(TEXT("-"), &A, &B) && Hour >= FCString::Atof(*A) && Hour < FCString::Atof(*B))
			{
				return true;
			}
		}
		return false;
	}

	float OffPeak(EMaraActivityPattern Activity)
	{
		switch (Activity)
		{
		case EMaraActivityPattern::Nocturnal: return 0.25f;
		case EMaraActivityPattern::Crepuscular: return 0.35f;
		default: return 0.6f;
		}
	}
}

void UMaraDriveSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	const UMaraSettings* S = UMaraSettings::Get();
	FaunaTable = S->Fauna.LoadSynchronous();
	SeasonTable = S->Seasonality.LoadSynchronous();
	BehaviourTable = S->SightingBehaviours.LoadSynchronous();
	GuestTable = S->GuestArchetypes.LoadSynchronous();
	if (!FaunaTable || !BehaviourTable || !GuestTable)
	{
		UE_LOG(LogMaraDrive, Warning, TEXT("MARA DataTables not set: Project Settings -> Game -> MARA"));
	}
}

void UMaraDriveSubsystem::StartDrive(const TArray<FMaraGuestState>& InGuests, int32 Month, float Rain,
                                     float DriveLengthHours)
{
	Guests = InGuests;
	for (FMaraGuestState& G : Guests)
	{
		G.Satisfaction = 0.f;
		G.Fear = 0.f;
		G.Stars = 0.f;
		G.TipUSD = 0.f;
		G.TimesSeen.Reset();
	}
	DriveRain = Rain;
	DriveLengthMin = DriveLengthHours * 60.f;
	LastSightingMinute = 0.f;
	LongestGapMin = 0.f;
	Breaches = 0;
	Fled = 0;
	bDriveActive = true;
}

float UMaraDriveSubsystem::GetHabituation(FName Species) const
{
	if (const float* H = Habituation.Find(Species))
	{
		return *H;
	}
	const FMaraFaunaRow* Row = FaunaTable ? FaunaTable->FindRow<FMaraFaunaRow>(Species, TEXT("Habituation")) : nullptr;
	return Row ? Row->DefaultHabituation : 0.7f;
}

float UMaraDriveSubsystem::ExpectedEncounters(FName Species, int32 Month, float LocalHour) const
{
	const FMaraFaunaRow* Row = FaunaTable ? FaunaTable->FindRow<FMaraFaunaRow>(Species, TEXT("Encounters")) : nullptr;
	if (!Row)
	{
		return 0.f;
	}
	float Lambda = Row->EncountersPerDrive;
	if (!Row->Seasonal.IsNone() && SeasonTable)
	{
		if (const FMaraSeasonalityRow* Season = SeasonTable->FindRow<FMaraSeasonalityRow>(Row->Seasonal, TEXT("Season")))
		{
			Lambda *= Season->ForMonth(Month);
		}
	}
	Lambda *= IsInPeak(Row->PeakHours, LocalHour) ? 1.f : OffPeak(Row->Activity);
	Lambda *= 0.4f + 0.6f * GetHabituation(Species);  // skittish animals move off before you find them
	return Lambda;
}

FMaraSightingResult UMaraDriveSubsystem::ReportSighting(const FMaraSightingReport& R)
{
	FMaraSightingResult Out;
	const FMaraFaunaRow* Fauna = FaunaTable ? FaunaTable->FindRow<FMaraFaunaRow>(R.Species, TEXT("Sighting")) : nullptr;
	const FMaraSightingBehaviourRow* Beh =
		BehaviourTable ? BehaviourTable->FindRow<FMaraSightingBehaviourRow>(R.Behaviour, TEXT("Sighting")) : nullptr;
	if (!Fauna || !Beh || !bDriveActive)
	{
		UE_LOG(LogMaraDrive, Warning, TEXT("ReportSighting ignored: %s/%s (drive active: %d)"), *R.Species.ToString(),
		       *R.Behaviour.ToString(), bDriveActive);
		return Out;
	}

	const double Hab = GetHabituation(R.Species);
	const double Stress = MaraScoring::DisturbanceStress(Fauna->StressSensitivity, Hab, R.ClosestDistanceM,
	                                                     Fauna->MinApproachVehicle_m, R.OtherVehicles, R.Noise);
	double Keep = 1.0;
	const MaraScoring::ESightingOutcome Outcome = MaraScoring::SightingOutcome(Stress, Keep);
	const double Value = MaraScoring::SightingValue(Fauna->BaseSightingValue, Beh->ValueMultiplier, R.ClosestDistanceM,
	                                                Fauna->MinApproachVehicle_m, R.LocalHour, Keep, R.OtherVehicles);

	Out.Stress = (float)Stress;
	Out.Outcome = (EMaraSightingOutcome)(uint8)Outcome;
	Out.Value = (float)Value;
	Out.bRuleBreach = MaraScoring::IsBreach(R.ClosestDistanceM, Fauna->MinApproachVehicle_m, R.OtherVehicles);
	Out.HabituationAfter = (float)MaraScoring::HabituationAfter(Hab, Stress);
	Habituation.Add(R.Species, Out.HabituationAfter);

	Breaches += Out.bRuleBreach ? 1 : 0;
	Fled += Outcome == MaraScoring::ESightingOutcome::Fled ? 1 : 0;
	LongestGapMin = FMath::Max(LongestGapMin, R.DriveMinute - LastSightingMinute);
	LastSightingMinute = R.DriveMinute;

	const bool bDangerousClose = (Fauna->ThreatLevel == EMaraThreatLevel::Aggressive ||
	                              Fauna->ThreatLevel == EMaraThreatLevel::Ambush) && R.ClosestDistanceM < CloseDangerM;

	for (FMaraGuestState& G : Guests)
	{
		const FMaraGuestArchetypeRow* A = GuestTable->FindRow<FMaraGuestArchetypeRow>(G.Archetype, TEXT("Guest"));
		if (!A)
		{
			continue;
		}
		TArray<FString> Wish;
		A->WishlistTags.ParseIntoArray(Wish, TEXT("|"));
		const int32 Seen = G.TimesSeen.FindRef(R.Species);
		const bool bFirstWish = Seen == 0 && Wish.Contains(R.Species.ToString());
		const double Weight = Fauna->Tier == EMaraFaunaTier::Bird ? A->BirdWeight : A->SightingWeight;
		G.Satisfaction += (float)MaraScoring::GuestSightingDelta(
			Value, Weight, Beh->ValueMultiplier, A->BehaviourWeight, bFirstWish, Seen, R.OtherVehicles,
			A->CrowdPenalty, R.Interpretation, A->InterpretationWeight, A->PhotoWeight,
			Outcome == MaraScoring::ESightingOutcome::Stayed);
		G.TimesSeen.Add(R.Species, Seen + 1);
		if (bDangerousClose)
		{
			G.Fear += 0.15f;
		}
	}

	OnSighting.Broadcast(R, Out);
	return Out;
}

TArray<FMaraGuestState> UMaraDriveSubsystem::EndDrive(float DrivingNoise)
{
	if (!bDriveActive)
	{
		return Guests;
	}
	LongestGapMin = FMath::Max(LongestGapMin, DriveLengthMin - LastSightingMinute);
	for (FMaraGuestState& G : Guests)
	{
		const FMaraGuestArchetypeRow* A = GuestTable->FindRow<FMaraGuestArchetypeRow>(G.Archetype, TEXT("Guest"));
		if (!A)
		{
			continue;
		}
		G.Satisfaction += (float)MaraScoring::GuestDriveEndDelta(LongestGapMin, A->PatienceMinutes, A->BaseFear, G.Fear,
		                                                          Breaches, A->InterpretationWeight, Fled,
		                                                          A->ComfortWeight, DrivingNoise, DriveRain);
		G.Stars = (float)MaraScoring::StarsFromSatisfaction(G.Satisfaction);
		G.TipUSD = (float)MaraScoring::TipUSD(A->TipBaseUSD, G.Stars);
	}
	bDriveActive = false;
	OnDriveEnded.Broadcast(Guests);
	return Guests;
}

bool UMaraDriveSubsystem::MayEnterReserve(int32 DayMinute)
{
	return MaraParkRules::MayEnterReserve(DayMinute);
}

bool UMaraDriveSubsystem::IsAfterCurfew(int32 DayMinute, bool bInReserve)
{
	return MaraParkRules::IsAfterCurfew(DayMinute, bInReserve);
}

bool UMaraDriveSubsystem::IsOffRoadAllowed(bool bInReserve, EMaraReserveZone Zone, float DistToMaraRiverM,
                                           bool bApproachingBigCat)
{
	return MaraParkRules::OffRoadAllowed(bInReserve, static_cast<int>(Zone), DistToMaraRiverM, bApproachingBigCat);
}

EMaraParkBreach UMaraDriveSubsystem::CheckSighting(int32 OthersAtSighting, int32 OthersWaiting, float MinutesHere,
                                                   float DistanceToAnimalM, bool bBigCat, bool bInMaraTriangle)
{
	return static_cast<EMaraParkBreach>(MaraParkRules::SightingBreach(OthersAtSighting, OthersWaiting, MinutesHere,
	                                                                  DistanceToAnimalM, bBigCat, bInMaraTriangle));
}

void UMaraDriveSubsystem::ReportParkBreach(EMaraParkBreach Breach)
{
	if (Breach == EMaraParkBreach::None) return;
	if (bDriveActive) ++Breaches;
	OnParkBreach.Broadcast(Breach);
}
