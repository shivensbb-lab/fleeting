#include "MaraRadioSubsystem.h"

#include "Engine/World.h"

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
