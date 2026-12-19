// MARA - the career save. Written when you go to sleep (the only way a day ends).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "MaraWorldTypes.h"
#include "MaraSaveGame.generated.h"

UCLASS()
class MARACORE_API UMaraSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY(SaveGame) int32 Version = 1;
	UPROPERTY(SaveGame) FMaraWorldState State;
};
