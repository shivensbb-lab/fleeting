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

	/** DT_Territories (FMaraTerritoryRow): resident prides, leopards, herds, hippo pods... */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraTerritoryRow"))
	TSoftObjectPtr<UDataTable> Territories;

	/** DT_WorldEvents (FMaraWorldEventRow): random daily events. */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraWorldEventRow"))
	TSoftObjectPtr<UDataTable> WorldEvents;

	/** DT_EventEffects (FMaraEventEffectRow): what each world event does (closures, visibility, attraction). */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraEventEffectRow"))
	TSoftObjectPtr<UDataTable> EventEffects;

	/** DT_SpeciesVisuals (FMaraSpeciesVisualRow): models, spacing and walking pace per species, for the spawner. */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraSpeciesVisualRow"))
	TSoftObjectPtr<UDataTable> SpeciesVisuals;

	/** DT_RoomItems (FMaraRoomItemRow): things you can buy for your room with your salary (doc 14). */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraRoomItemRow"))
	TSoftObjectPtr<UDataTable> RoomItems;

	/** DT_SpeciesBehaviour (FMaraSpeciesBehaviourRow): speeds and reactions per species (doc 15), for the herds. */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraSpeciesBehaviourRow"))
	TSoftObjectPtr<UDataTable> SpeciesBehaviour;

	/** DT_RadioLines (FMaraRadioLineRow): what rangers, guides and camp staff say on the radio. */
	UPROPERTY(Config, EditAnywhere, Category = "Data", meta = (RowType = "/Script/MaraCore.MaraRadioLineRow"))
	TSoftObjectPtr<UDataTable> RadioLines;

	/** World position of the top-left corner (north-west) of terrain tile x0_y0, i.e. the tiled Landscape's origin.
	 *  The Landscape must be unrotated (X east, Y south). */
	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FVector LandscapeGridOrigin = FVector::ZeroVector;

	/** Ridge Camp, on the river in home cell (5,2), 1.6 km north of the reserve, in Landscape-grid local cm (add
	 *  LandscapeGridOrigin for world space). 35.1509 E, 1.3170 S. Where you wake and where the tent bed is. */
	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FVector CampGridLocalCm = FVector(3907968.0, 1927164.0, 0.0);

	/** Real minutes per in-game 24 h. Shiv: 10 real minutes per game hour = 240. Same speed whatever you're doing. */
	UPROPERTY(Config, EditAnywhere, Category = "Open World", meta = (ClampMin = "1"))
	float RealMinutesPerGameDay = 240.f;

	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FString SaveSlot = TEXT("MaraCareer");

	/** Grade name (DT_Career row) the career starts in. */
	UPROPERTY(Config, EditAnywhere, Category = "Open World")
	FName StartGrade = TEXT("Spotter");

	UPROPERTY(Config, EditAnywhere, Category = "Open World", meta = (ClampMin = "0", ClampMax = "1"))
	float StartCommunityGoodwill = 0.1f;

	static const UMaraSettings* Get() { return GetDefault<UMaraSettings>(); }
};
