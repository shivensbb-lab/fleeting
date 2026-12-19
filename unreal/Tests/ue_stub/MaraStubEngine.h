// Engine-level stand-ins (actors, subsystems, DataTables, save games, ticker). See CoreMinimal.h for what the stub
// is and isn't. All engine include paths MaraCore uses point here.
#pragma once

#include "CoreMinimal.h"

// ---- ticker ----
struct FTSTicker
{
	struct FDelegateHandle
	{
		uint64 Id = 0;
	};
	static FTSTicker& GetCoreTicker() { static FTSTicker T; return T; }
	FDelegateHandle AddTicker(const FTickerDelegate& D, float Delay = 0.f) { (void)D; (void)Delay; return FDelegateHandle{1}; }
	void RemoveTicker(FDelegateHandle H) { (void)H; }
};

// ---- world, actors, components ----
enum ELevelTick { LEVELTICK_TimeOnly, LEVELTICK_ViewportsOnly, LEVELTICK_All, LEVELTICK_PauseTick };
enum class ECollisionChannel : uint8 { ECC_WorldStatic, ECC_WorldDynamic, ECC_Pawn, ECC_Visibility, ECC_Camera };
using ECollisionChannel_Legacy = ECollisionChannel;
constexpr ECollisionChannel ECC_WorldStatic = ECollisionChannel::ECC_WorldStatic;
constexpr ECollisionChannel ECC_Visibility = ECollisionChannel::ECC_Visibility;

struct FTickFunction
{
	bool bCanEverTick = false;
	bool bStartWithTickEnabled = true;
	float TickInterval = 0.f;
};
struct FActorTickFunction : FTickFunction
{
};
struct FActorComponentTickFunction : FTickFunction
{
};

struct FHitResult
{
	FVector ImpactPoint;
	FVector Location;
	FVector ImpactNormal;
	bool bBlockingHit = false;
};

struct FCollisionQueryParams
{
	FCollisionQueryParams() = default;
	FCollisionQueryParams(FName Tag, bool bTraceComplex = false, const class AActor* Ignore = nullptr)
	{
		(void)Tag; (void)bTraceComplex; (void)Ignore;
	}
	void AddIgnoredActor(const class AActor*) {}
};

enum class ESpawnActorCollisionHandlingMethod : uint8 { Undefined, AlwaysSpawn, AdjustIfPossibleButAlwaysSpawn };
struct FActorSpawnParameters
{
	class AActor* Owner = nullptr;
	FName Name;
	ESpawnActorCollisionHandlingMethod SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::Undefined;
};

class UActorComponent;
class USceneComponent;
class AActor : public UObject
{
public:
	FActorTickFunction PrimaryActorTick;
	virtual void BeginPlay() {}
	virtual void EndPlay(int32) {}
	virtual void Tick(float DeltaSeconds) { (void)DeltaSeconds; }
	virtual void Destroyed() {}
	FVector GetActorLocation() const { return FVector(); }
	FRotator GetActorRotation() const { return FRotator(); }
	FVector GetActorForwardVector() const { return FVector(1, 0, 0); }
	bool SetActorLocation(const FVector& L, bool bSweep = false) { (void)L; (void)bSweep; return true; }
	bool SetActorRotation(const FRotator& R) { (void)R; return true; }
	bool SetActorLocationAndRotation(const FVector& L, const FRotator& R) { (void)L; (void)R; return true; }
	void SetActorHiddenInGame(bool) {}
	void SetActorTickEnabled(bool) {}
	void SetActorScale3D(const FVector&) {}
	virtual FVector GetVelocity() const { return FVector(); }
	bool Destroy() { return true; }
	UWorld* GetWorld() const override { return nullptr; }
	class UGameInstance* GetGameInstance() const { return nullptr; }
	template <typename T> T* FindComponentByClass() const { return nullptr; }
	USceneComponent* GetRootComponent() const { return nullptr; }
	void SetRootComponent(USceneComponent*) {}
	template <typename T> T* CreateDefaultSubobject(FName Name) { (void)Name; return nullptr; }
	bool HasActorBegunPlay() const { return true; }
	void SetLifeSpan(float) {}
};
class APawn : public AActor
{
};

class UActorComponent : public UObject
{
public:
	FActorComponentTickFunction PrimaryComponentTick;
	virtual void BeginPlay() {}
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
	{
		(void)DeltaTime; (void)TickType; (void)ThisTickFunction;
	}
	AActor* GetOwner() const { return nullptr; }
	UWorld* GetWorld() const override { return nullptr; }
	void RegisterComponent() {}
	void DestroyComponent(bool bPromoteChildren = false) { (void)bPromoteChildren; }
};
class USceneComponent : public UActorComponent
{
public:
	void SetupAttachment(USceneComponent*) {}
	FVector GetComponentLocation() const { return FVector(); }
};
namespace ECollisionEnabled
{
	enum Type { NoCollision, QueryOnly, PhysicsOnly, QueryAndPhysics };
}
class UPrimitiveComponent : public USceneComponent
{
public:
	void SetCollisionEnabled(ECollisionEnabled::Type) {}
	void SetCastShadow(bool) {}
};
class UStaticMesh : public UObject
{
};
class UMaterialInterface : public UObject
{
};
class UStaticMeshComponent : public UPrimitiveComponent
{
public:
	bool SetStaticMesh(UStaticMesh*) { return true; }
};
class UInstancedStaticMeshComponent : public UStaticMeshComponent
{
public:
	int32 AddInstance(const FTransform& T, bool bWorldSpace = false) { (void)T; (void)bWorldSpace; return 0; }
	bool UpdateInstanceTransform(int32 I, const FTransform& T, bool bWorldSpace = false, bool bMarkRenderStateDirty = false,
	                             bool bTeleport = false)
	{
		(void)I; (void)T; (void)bWorldSpace; (void)bMarkRenderStateDirty; (void)bTeleport;
		return true;
	}
	void ClearInstances() {}
	int32 GetInstanceCount() const { return 0; }
	void SetCullDistances(int32 Start, int32 End) { (void)Start; (void)End; }
	void MarkRenderStateDirty() {}
};
class UHierarchicalInstancedStaticMeshComponent : public UInstancedStaticMeshComponent
{
};
class ULightComponent : public USceneComponent
{
public:
	void SetIntensity(float) {}
};
class ADirectionalLight : public AActor
{
public:
	ULightComponent* GetLightComponent() const { return nullptr; }
};

class UGameInstance;
class UWorld : public UObject
{
public:
	bool IsPaused() const { return false; }
	double GetTimeSeconds() const { return 0; }
	template <typename T> T* GetSubsystem() const { return nullptr; }
	UGameInstance* GetGameInstance() const { return nullptr; }
	template <typename T> T* SpawnActor(UClass* Class, const FVector& L, const FRotator& R,
	                                    const FActorSpawnParameters& P = FActorSpawnParameters())
	{
		(void)Class; (void)L; (void)R; (void)P;
		return nullptr;
	}
	template <typename T> T* SpawnActor(UClass* Class, const FTransform& X,
	                                    const FActorSpawnParameters& P = FActorSpawnParameters())
	{
		(void)Class; (void)X; (void)P;
		return nullptr;
	}
	bool LineTraceSingleByChannel(FHitResult& Out, const FVector& Start, const FVector& End, ECollisionChannel Ch,
	                              const FCollisionQueryParams& Params = FCollisionQueryParams()) const
	{
		(void)Out; (void)Start; (void)End; (void)Ch; (void)Params;
		return false;
	}
	class APlayerController* GetFirstPlayerController() const { return nullptr; }
};
class APlayerController : public AActor
{
public:
	APawn* GetPawn() const { return nullptr; }
};

// ---- subsystems ----
class USubsystem : public UObject
{
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const { (void)Outer; return true; }
};
class FSubsystemCollectionBase
{
public:
	template <typename T> T* InitializeDependency() { return nullptr; }
};
class UGameInstanceSubsystem : public USubsystem
{
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) { (void)Collection; }
	virtual void Deinitialize() {}
	UGameInstance* GetGameInstance() const { return nullptr; }
};
class UWorldSubsystem : public USubsystem
{
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) { (void)Collection; }
	virtual void Deinitialize() {}
	UWorld* GetWorld() const override { return nullptr; }
};
class UGameInstance : public UObject
{
public:
	template <typename T> T* GetSubsystem() const { return nullptr; }
	UWorld* GetWorld() const override { return nullptr; }
};

// ---- data ----
struct FTableRowBase
{
	virtual ~FTableRowBase() = default;
};
class UDataTable : public UObject
{
public:
	template <typename T> T* FindRow(FName RowName, const FString& Context, bool bWarnIfMissing = true) const
	{
		(void)RowName; (void)Context; (void)bWarnIfMissing;
		return nullptr;
	}
	TArray<FName> GetRowNames() const { return TArray<FName>(); }
	// Real: template <class T> void ForeachRow(const FString&, TFunctionRef<void(const FName& Key, const T& Value)>) const
	template <class T> void ForeachRow(const FString& Context, TFunctionRef<void(const FName& Key, const T& Value)> Pred) const
	{
		(void)Context; (void)Pred;
	}
	template <typename T> void GetAllRows(const FString& Context, TArray<T*>& Out) const { (void)Context; Out.Reset(); }
};
class UDeveloperSettings : public UObject
{
public:
	virtual FName GetCategoryName() const { return FName(); }
};
class USaveGame : public UObject
{
};
class UGameplayStatics : public UObject
{
public:
	static bool DoesSaveGameExist(const FString& Slot, int32 User) { (void)Slot; (void)User; return false; }
	static USaveGame* LoadGameFromSlot(const FString& Slot, int32 User) { (void)Slot; (void)User; return nullptr; }
	static bool SaveGameToSlot(USaveGame* Save, const FString& Slot, int32 User) { (void)Save; (void)Slot; (void)User; return true; }
	static USaveGame* CreateSaveGameObject(TSubclassOf<USaveGame> Class) { (void)Class; return nullptr; }
	static class UGameInstance* GetGameInstance(const UObject* Ctx) { (void)Ctx; return nullptr; }
	static APawn* GetPlayerPawn(const UObject* Ctx, int32 Index) { (void)Ctx; (void)Index; return nullptr; }
};

// ---- modules ----
class IModuleInterface
{
public:
	virtual ~IModuleInterface() = default;
	virtual void StartupModule() {}
	virtual void ShutdownModule() {}
};
class FDefaultModuleImpl : public IModuleInterface
{
};
class FDefaultGameModuleImpl : public FDefaultModuleImpl
{
};
#define IMPLEMENT_MODULE(Impl, Name) static Impl MaraStubModule_##Name;
#define IMPLEMENT_PRIMARY_GAME_MODULE(Impl, Name, Game) static Impl MaraStubModule_##Name;
