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

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraCareerRow"))
	TSoftObjectPtr<UDataTable> Career;

	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraAreaRow"))
	TSoftObjectPtr<UDataTable> Areas;

	/** World position of the top-left corner (north-west) of terrain tile x0_y0, i.e. the tiled Landscape's origin.
	 *  The Landscape must be unrotated (X east, Y south). */
	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FVector LandscapeGridOrigin = FVector::ZeroVector;

	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FString SaveSlot = TEXT("MaraCareer");

	/** Grade name (DT_Career row) the career starts in. */
	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FName StartGrade = TEXT("Spotter");

	UPROPERTY(Config, EditAnywhere, Category = "Open World", meta = (ClampMin = "0", ClampMax = "1"))
	float StartCommunityGoodwill = 0.1f;

	static const UMaraSettings* Get() { return GetDefault<UMaraSettings>(); }
};
