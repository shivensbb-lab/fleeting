#include "MaraVehicleStateComponent.h"

#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "MaraDataRows.h"
#include "MaraScoring.h"
#include "MaraSettings.h"
#include "MaraWildlifeSubsystem.h"

namespace
{
	/** Roll faults every this many km, so chances stay small and frame-rate independent. */
	constexpr float FaultRollKm = 0.5f;
}

UMaraVehicleStateComponent::UMaraVehicleStateComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.25f;
}

void UMaraVehicleStateComponent::BeginPlay()
{
	Super::BeginPlay();
	const UMaraSettings* S = UMaraSettings::Get();
	VehicleTable = S->Vehicles.LoadSynchronous();
	FaultTable = S->VehicleFaults.LoadSynchronous();
	if (const FMaraVehicleRow* Row = VehicleTable ? VehicleTable->FindRow<FMaraVehicleRow>(VehicleRow, TEXT("Vehicle")) : nullptr)
	{
		FuelL = Row->FuelTankL;
		FuelUseL100km = Row->FuelUseL100km;
		IdleFuelLph = Row->IdleFuelLph;
		EngineNoise = Row->EngineNoise;
		Reliability = Row->BaseReliability;
	}
}

void UMaraVehicleStateComponent::SetEngineOn(bool bOn)
{
	if (bOn && FuelL <= 0.f)
	{
		OnOutOfFuel.Broadcast();
		return;
	}
	bEngineOn = bOn;
}

void UMaraVehicleStateComponent::Refuel(float Litres)
{
	const FMaraVehicleRow* Row = VehicleTable ? VehicleTable->FindRow<FMaraVehicleRow>(VehicleRow, TEXT("Refuel")) : nullptr;
	FuelL = FMath::Min(FuelL + Litres, Row ? Row->FuelTankL : 130.f);
}

float UMaraVehicleStateComponent::GetNoise() const
{
	if (!bEngineOn)
	{
		return 0.f;
	}
	const float SpeedKmh = GetOwner() ? GetOwner()->GetVelocity().Size() * 0.036f : 0.f;
	const float Stuck = (Surface == EMaraSurface::BlackCottonWet || Surface == EMaraSurface::SandLugga) ? 0.2f : 0.f;
	return FMath::Clamp(EngineNoise * (0.4f + SpeedKmh / 40.f) + Stuck, 0.f, 1.f);
}

float UMaraVehicleStateComponent::RoughMult() const
{
	return (Surface == EMaraSurface::LongGrass || Surface == EMaraSurface::SandLugga) ? 3.f : 1.f;
}

float UMaraVehicleStateComponent::MudMult() const
{
	return Surface == EMaraSurface::BlackCottonWet ? 1.f : 0.f;  // 1 = wet: apply each fault row's MudMult
}

void UMaraVehicleStateComponent::TickComponent(float DeltaTime, ELevelTick TickType,
                                               FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!bEngineOn || !GetOwner())
	{
		return;
	}
	const float Km = GetOwner()->GetVelocity().Size() * DeltaTime / 100000.f;  // cm -> km
	KmToday += Km;
	FuelL -= Km * FuelUseL100km / 100.f + IdleFuelLph * DeltaTime / 3600.f;
	if (FuelL <= 0.f)
	{
		FuelL = 0.f;
		bEngineOn = false;
		OnOutOfFuel.Broadcast();
		return;
	}
	PendingKm += Km;
	if (PendingKm >= FaultRollKm)
	{
		RollFaults(PendingKm);
		PendingKm = 0.f;
	}
}

void UMaraVehicleStateComponent::RollFaults(float Km)
{
	if (!FaultTable)
	{
		return;
	}
	// Today's events: rain soaks dry black cotton, and weather raises the fault chance (DT_EventEffects).
	float EventFaultMult = 1.f;
	bool bRainSoaked = false;
	const UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
	if (const UMaraWildlifeSubsystem* Wild = GI ? GI->GetSubsystem<UMaraWildlifeSubsystem>() : nullptr)
	{
		const FMaraWorldEffects Fx = Wild->GetEffectsAt(GetOwner() ? GetOwner()->GetActorLocation() : FVector::ZeroVector);
		EventFaultMult = Fx.FaultChanceMult;
		bRainSoaked = Fx.bBlackCottonClosed && Surface == EMaraSurface::BlackCottonDry;
	}
	const bool bWet = MudMult() > 0.f || bRainSoaked;
	FaultTable->ForeachRow<FMaraVehicleFaultRow>(TEXT("Faults"), [&](const FName& Name, const FMaraVehicleFaultRow& F)
	{
		if (ActiveFaults.Contains(Name))
		{
			return;
		}
		const double P = MaraScoring::FaultChance(F.BasePer100km, Km, RoughMult() > 1.f ? (double)F.RoughGroundMult : 1.0,
		                                          bWet ? (double)F.MudMult : 1.0,
		                                          bDailyCheckDone ? 1.0 : (double)F.SkippedCheckMult,
		                                          Reliability);
		if (FMath::FRand() < P * EventFaultMult)
		{
			ActiveFaults.Add(Name);
			OnFault.Broadcast(Name);
		}
	});
}
