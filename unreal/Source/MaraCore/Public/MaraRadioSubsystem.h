// MARA - the guides' VHF radio: channels, coded sighting reports, rival-guide chatter and network goodwill.
// Messages are data; UI/audio (voice lines in Maa, Swahili, English) subscribe to OnMessage.
//
// Not compiled yet (no .uproject in this repo).

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "MaraDataRows.h"
#include "Engine/DataTable.h"
#include "MaraRadioSubsystem.generated.h"

USTRUCT(BlueprintType)
struct FMaraRadioMessage
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) EMaraRadioChannel Channel = EMaraRadioChannel::ConservancyGuides;
	/** Who's talking: "Player", a rival guide's id, "Camp", "Ranger". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Sender;
	/** DT_Fauna row the message is about (None for chatter). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Species;
	/** Code word used on air (e.g. the guides' nickname for leopard), shown decoded once the player has learnt it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName CodeWord;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector WorldLocation = FVector::ZeroVector;
	/** 0..1, rivals sometimes exaggerate or report late. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Reliability = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Text;
	UPROPERTY(BlueprintReadOnly) double GameTimeSeconds = 0.0;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FMaraOnRadioMessage, const FMaraRadioMessage&, Message);

UCLASS()
class MARACORE_API UMaraRadioSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Loads DT_RadioLines and listens to the drive subsystem's park breaches, so a ranger calls each one in. */
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	void Send(FMaraRadioMessage Message);

	/** Picks a line for Trigger from DT_RadioLines (by weight, Roll in 0..1), fills its {Tokens} (keys without the
	 *  braces, e.g. "Species"), sends it and returns true. False if no line exists for the trigger. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	bool SayLine(EMaraRadioTrigger Trigger, const TMap<FString, FString>& Tokens, float Roll);

	/** Ranger call for a park-rule breach (bound to UMaraDriveSubsystem::OnParkBreach). */
	UFUNCTION()
	void HandleParkBreach(EMaraParkBreach Breach);

	/** Player shares a sighting: goodwill up, unless the sighting is already crowded or it was a den/rule-sensitive one. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	void PlayerSharesSighting(FName Species, FVector Location, int32 VehiclesAlreadyThere, bool bSensitive);

	/** Player helps a stuck or broken-down vehicle. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	void PlayerHelpedVehicle() { AddGoodwill(0.05f); }

	/** Player overstays at a capped sighting while others wait. */
	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	void PlayerHoggedSighting() { AddGoodwill(-0.04f); }

	UFUNCTION(BlueprintCallable, Category = "MARA|Radio")
	void LearnCodeWord(FName CodeWord) { KnownCodeWords.Add(CodeWord); }

	UFUNCTION(BlueprintPure, Category = "MARA|Radio")
	bool KnowsCodeWord(FName CodeWord) const { return KnownCodeWords.Contains(CodeWord); }

	/** 0..1. Higher goodwill = rivals share earlier and more honestly. */
	UFUNCTION(BlueprintPure, Category = "MARA|Radio")
	float GetNetworkGoodwill() const { return NetworkGoodwill; }

	/** How likely a rival guide is to share a sighting with the player right now. */
	UFUNCTION(BlueprintPure, Category = "MARA|Radio")
	float RivalShareChance(float SightingValue) const;

	UPROPERTY(BlueprintAssignable) FMaraOnRadioMessage OnMessage;

	UFUNCTION(BlueprintPure, Category = "MARA|Radio")
	const TArray<FMaraRadioMessage>& GetLog() const { return Log; }

private:
	void AddGoodwill(float Delta) { NetworkGoodwill = FMath::Clamp(NetworkGoodwill + Delta, 0.f, 1.f); }

	UPROPERTY(Transient) TObjectPtr<UDataTable> LinesTable;
	UPROPERTY() TArray<FMaraRadioMessage> Log;
	UPROPERTY() TSet<FName> KnownCodeWords;
	UPROPERTY() float NetworkGoodwill = 0.4f;
};
