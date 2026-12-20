#include "MaraRadioSubsystem.h"

#include "Engine/World.h"
#include "MaraDriveSubsystem.h"
#include "MaraRadioLines.h"
#include "MaraSettings.h"

#include <vector>

namespace
{
	constexpr int32 MaxLog = 200;
}

void UMaraRadioSubsystem::Send(FMaraRadioMessage Message)
{
	if (const UWorld* World = GetWorld())
	{
		Message.GameTimeSeconds = World->GetTimeSeconds();
	}
	Log.Add(Message);
	if (Log.Num() > MaxLog)
	{
		Log.RemoveAt(0, Log.Num() - MaxLog);
	}
	OnMessage.Broadcast(Message);
}

void UMaraRadioSubsystem::PlayerSharesSighting(FName Species, FVector Location, int32 VehiclesAlreadyThere, bool bSensitive)
{
	FMaraRadioMessage M;
	M.Channel = EMaraRadioChannel::ConservancyGuides;
	M.Sender = TEXT("Player");
	M.Species = Species;
	M.WorldLocation = Location;
	Send(M);

	if (bSensitive)
	{
		// Broadcasting a den or a stressed cheetah draws a crowd: the good guides don't do this
		AddGoodwill(-0.05f);
	}
	else if (VehiclesAlreadyThere >= 4)
	{
		AddGoodwill(0.0f);  // flooding an already-full sighting earns nothing
	}
	else
	{
		AddGoodwill(0.03f);
	}
}

float UMaraRadioSubsystem::RivalShareChance(float SightingValue) const
{
	// Rivals keep the very best sightings for their own guests unless they trust you
	const float Rarity = FMath::Clamp(SightingValue / 100.f, 0.f, 1.f);
	return FMath::Clamp(0.25f + 0.6f * NetworkGoodwill - 0.3f * Rarity * (1.f - NetworkGoodwill), 0.05f, 0.95f);
}

void UMaraRadioSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	LinesTable = UMaraSettings::Get()->RadioLines.LoadSynchronous();
	if (UMaraDriveSubsystem* Drive = Collection.InitializeDependency<UMaraDriveSubsystem>())
	{
		Drive->OnParkBreach.AddUniqueDynamic(this, &UMaraRadioSubsystem::HandleParkBreach);
	}
}

bool UMaraRadioSubsystem::SayLine(EMaraRadioTrigger Trigger, const TMap<FString, FString>& Tokens, float Roll)
{
	if (!LinesTable) return false;
	TArray<FMaraRadioLineRow*> Rows;
	LinesTable->GetAllRows<FMaraRadioLineRow>(TEXT("SayLine"), Rows);
	TArray<FMaraRadioLineRow*> Candidates;
	std::vector<double> Weights;
	for (FMaraRadioLineRow* Row : Rows)
	{
		if (Row && Row->Trigger == Trigger)
		{
			Candidates.Add(Row);
			Weights.push_back(Row->Weight);
		}
	}
	const int Index = MaraRadioLines::PickIndex(Weights, Roll);
	if (Index < 0) return false;
	const FMaraRadioLineRow& Pick = *Candidates[Index];

	FString Text = Pick.Line.ToString();
	for (const auto& Pair : Tokens)
	{
		FString Pattern(TEXT("{"));
		Pattern += Pair.Key;
		Pattern += FString(TEXT("}"));
		Text = Text.Replace(*Pattern, *Pair.Value);
	}
	FMaraRadioMessage M;
	M.Channel = Pick.Channel;
	M.Sender = Pick.Speaker;
	M.Text = FText::FromString(Text);
	Send(M);
	return true;
}

void UMaraRadioSubsystem::HandleParkBreach(EMaraParkBreach Breach)
{
	const int Trigger = MaraRadioLines::TriggerForBreach(static_cast<int>(Breach));
	if (Trigger < 0) return;
	SayLine(static_cast<EMaraRadioTrigger>(Trigger), TMap<FString, FString>(), FMath::FRand());
	AddGoodwill(-0.02f);  // rivals hear the ranger too
}
