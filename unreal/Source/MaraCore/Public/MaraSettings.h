// Project Settings -> Game -> MARA: points the systems at the DataTables imported from /mara/data/*.csv.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "MaraSettings.generated.h"

class UDataTable;

UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "MARA"))
class MARACORE_API UMaraSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraFaunaRow"))
	TSoftObjectPtr<UDataTable> Fauna;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraSeasonalityRow"))
	TSoftObjectPtr<UDataTable> Seasonality;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraSightingBehaviourRow"))
	TSoftObjectPtr<UDataTable> SightingBehaviours;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraGuestArchetypeRow"))
	TSoftObjectPtr<UDataTable> GuestArchetypes;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraVehicleRow"))
	TSoftObjectPtr<UDataTable> Vehicles;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraVehicleFaultRow"))
	TSoftObjectPtr<UDataTable> VehicleFaults;

	static const UMaraSettings* Get() { return GetDefault<UMaraSettings>(); }
};
