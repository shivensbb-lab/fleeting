#include "MaraVehicleStateComponent.h"

#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "MaraDataRows.h"
#include "MaraScoring.h"
#include "MaraSettings.h"
#include "MaraVehicle.h"
#include "MaraWildlifeSubsystem.h"
#include "MaraWorldSubsystem.h"

namespace
{
	/** Roll faults every this many km, so chances stay small and frame-rate independent. */
	constexpr float FaultRollKm = 0.5f;
	const FName StuckMudRow(TEXT("StuckMud"));
	const FName StuckSandRow(TEXT("StuckSand"));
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
		TopSpeedKmh = Row->TopSpeedKmh;
		WadingDepthMm = Row->WadingDepthMm;
	}
}

float UMaraVehicleStateComponent::GetGripMultiplier() const
{
	return static_cast<float>(MaraVehicle::Grip(static_cast<int>(Surface), static_cast<int>(DriveMode), bDiffLock));
}

float UMaraVehicleStateComponent::GetDragMultiplier() const
{
	return static_cast<float>(MaraVehicle::Drag(static_cast<int>(Surface)));
}

float UMaraVehicleStateComponent::GetSensibleTopSpeedKmh() const
{
	return static_cast<float>(MaraVehicle::TopSpeedKmh(static_cast<int>(Surface), static_cast<int>(DriveMode), TopSpeedKmh));
}

float UMaraVehicleStateComponent::GetMaxSteer() const
{
	return static_cast<float>(MaraVehicle::MaxSteer(bDiffLock && DriveMode != EMaraDriveMode::TwoHigh));
}

EMaraFordResult UMaraVehicleStateComponent::CheckFord(float WaterDepthMm) const
{
	const float SpeedKmh = GetOwner() ? GetOwner()->GetVelocity().Size() * 0.036f : 0.f;
	return static_cast<EMaraFordResult>(MaraVehicle::FordCheck(WaterDepthMm, WadingDepthMm, SpeedKmh));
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
	const float SpeedKmh = GetOwner()->GetVelocity().Size() * 0.036f;            // cm/s -> km/h
	if (MaraVehicle::SpeedingStep(SpeedingTimerS, SpeedKmh, SpeedLimitKmh, DeltaTime))
	{
		const UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
		if (UMaraWorldSubsystem* WorldSys = GI ? GI->GetSubsystem<UMaraWorldSubsystem>() : nullptr)
		{
			WorldSys->FineParkRuleBreach();
		}
		OnSpeeding.Broadcast(SpeedLimitKmh);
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
	// Bogging down depends on how you drive: 2H and crawling dig you in, 4L with the diff lock gets you through
	const float SpeedKmh = GetOwner() ? GetOwner()->GetVelocity().Size() * 0.036f : 0.f;
	const double DrivingStuckMult = MaraVehicle::StuckMult(static_cast<int>(Surface), static_cast<int>(DriveMode), bDiffLock, SpeedKmh);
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
		const double HowYouDrive = (Name == StuckMudRow || Name == StuckSandRow) ? DrivingStuckMult : 1.0;
		if (FMath::FRand() < P * EventFaultMult * HowYouDrive)
		{
			ActiveFaults.Add(Name);
			OnFault.Broadcast(Name);
		}
	});
}
