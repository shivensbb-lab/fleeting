// Stand-in for the Unreal Engine headers, so the MaraCore Unreal classes can be compile-checked in a sandbox
// without Unreal (bash mara/tools/test_all.sh, step 4). It only declares what MaraCore uses, with the real
// signatures (UE 5.4+). It catches typos, wrong types, missing members and shadowing; it can't prove the code works
// in the engine. When MaraCore starts using a new engine API, add it here as the engine declares it.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <initializer_list>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

// ---- basic types and macros ----
using int8 = int8_t;
using uint8 = uint8_t;
using int16 = int16_t;
using uint16 = uint16_t;
using int32 = int32_t;
using uint32 = uint32_t;
using int64 = int64_t;
using uint64 = uint64_t;
using TCHAR = char;  // the stub uses narrow strings, so TEXT("x") is just "x"

#define TEXT(x) x
#define TCHAR_TO_ANSI(x) (x)
#define ANSI_TO_TCHAR(x) (x)
#define MARACORE_API
#define INDEX_NONE (-1)
#define UCLASS(...)
#define USTRUCT(...)
#define UENUM(...)
#define UPROPERTY(...)
#define UFUNCTION(...)
#define UMETA(...)
#define UE_ARRAY_COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define check(x) ((void)(x))
#define ensure(x) (!!(x))
#define ensureMsgf(x, ...) (!!(x))
#define checkf(x, ...) ((void)(x))

// GENERATED_BODY(): the per-header *.generated.h written by check_unreal_sources.sh defines MARA_GB_<line>
// (typedef of Super, StaticClass/StaticStruct) for the class or struct declared at that line.
#define MARA_GB_CAT2(a, b) a##b
#define MARA_GB_CAT(a, b) MARA_GB_CAT2(a, b)
#define GENERATED_BODY() MARA_GB_CAT(MARA_GB_, __LINE__)
#define GENERATED_UCLASS_BODY() GENERATED_BODY()
#define GENERATED_USTRUCT_BODY() GENERATED_BODY()

// ---- logging ----
enum class ELogVerbosity : uint8 { Fatal, Error, Warning, Display, Log, Verbose, VeryVerbose };
struct FLogCategoryBase { const char* Name; };
#define DEFINE_LOG_CATEGORY_STATIC(Name, Default, Compile) static FLogCategoryBase Name{#Name};
#define DECLARE_LOG_CATEGORY_EXTERN(Name, Default, Compile) extern FLogCategoryBase Name;
#define DEFINE_LOG_CATEGORY(Name) FLogCategoryBase Name{#Name};
template <typename... A> inline void MaraStubLog(const FLogCategoryBase&, ELogVerbosity, const char* Fmt, A&&...) { (void)Fmt; }
#define UE_LOG(Cat, Verb, Fmt, ...) MaraStubLog(Cat, ELogVerbosity::Verb, Fmt, ##__VA_ARGS__)

// ---- containers ----
template <typename T> struct TArray
{
	std::vector<T> V;
	TArray() = default;
	TArray(std::initializer_list<T> L) : V(L) {}
	int32 Num() const { return (int32)V.size(); }
	bool IsEmpty() const { return V.empty(); }
	bool IsValidIndex(int32 I) const { return I >= 0 && I < Num(); }
	int32 Add(const T& X) { V.push_back(X); return Num() - 1; }
	int32 Add(T&& X) { V.push_back(std::move(X)); return Num() - 1; }
	template <typename... A> int32 Emplace(A&&... Args) { V.emplace_back(std::forward<A>(Args)...); return Num() - 1; }
	int32 AddUnique(const T& X) { const int32 I = Find(X); return I != INDEX_NONE ? I : Add(X); }
	int32 AddDefaulted(int32 Count = 1) { const int32 I = Num(); V.resize(V.size() + Count); return I; }
	T& AddDefaulted_GetRef() { V.emplace_back(); return V.back(); }
	void Append(const TArray& O) { V.insert(V.end(), O.V.begin(), O.V.end()); }
	void SetNum(int32 N) { V.resize(N); }
	void Reserve(int32 N) { V.reserve(N); }
	void Reset(int32 = 0) { V.clear(); }
	void Empty(int32 = 0) { V.clear(); }
	void RemoveAt(int32 I, int32 Count = 1) { V.erase(V.begin() + I, V.begin() + I + Count); }
	void RemoveAtSwap(int32 I) { std::swap(V[I], V.back()); V.pop_back(); }
	int32 Remove(const T& X) { const auto N = V.size(); V.erase(std::remove(V.begin(), V.end(), X), V.end()); return (int32)(N - V.size()); }
	template <typename P> int32 RemoveAll(P Pred) { const auto N = V.size(); V.erase(std::remove_if(V.begin(), V.end(), Pred), V.end()); return (int32)(N - V.size()); }
	int32 Find(const T& X) const { auto It = std::find(V.begin(), V.end(), X); return It == V.end() ? INDEX_NONE : (int32)(It - V.begin()); }
	template <typename K> int32 IndexOfByKey(const K& X) const { for (int32 I = 0; I < Num(); ++I) if (V[I] == X) return I; return INDEX_NONE; }
	template <typename P> int32 IndexOfByPredicate(P Pred) const { for (int32 I = 0; I < Num(); ++I) if (Pred(V[I])) return I; return INDEX_NONE; }
	template <typename P> T* FindByPredicate(P Pred) { for (T& X : V) if (Pred(X)) return &X; return nullptr; }
	template <typename P> const T* FindByPredicate(P Pred) const { for (const T& X : V) if (Pred(X)) return &X; return nullptr; }
	bool Contains(const T& X) const { return Find(X) != INDEX_NONE; }
	template <typename P> bool ContainsByPredicate(P Pred) const { return IndexOfByPredicate(Pred) != INDEX_NONE; }
	void Sort() { std::sort(V.begin(), V.end()); }
	template <typename P> void Sort(P Pred) { std::sort(V.begin(), V.end(), Pred); }
	template <typename P> void StableSort(P Pred) { std::stable_sort(V.begin(), V.end(), Pred); }
	T& Last() { return V.back(); }
	const T& Last() const { return V.back(); }
	T Pop() { T X = V.back(); V.pop_back(); return X; }
	T* GetData() { return V.data(); }
	T& operator[](int32 I) { return V[I]; }
	const T& operator[](int32 I) const { return V[I]; }
	typename std::vector<T>::iterator begin() { return V.begin(); }
	typename std::vector<T>::iterator end() { return V.end(); }
	typename std::vector<T>::const_iterator begin() const { return V.begin(); }
	typename std::vector<T>::const_iterator end() const { return V.end(); }
};

template <typename K, typename T> struct TPair
{
	K Key;
	T Value;
};

template <typename K, typename T> struct TMap
{
	std::vector<TPair<K, T>> P;
	int32 Num() const { return (int32)P.size(); }
	bool IsEmpty() const { return P.empty(); }
	T& Add(const K& Key, const T& Value) { if (T* E = Find(Key)) { *E = Value; return *E; } P.push_back({Key, Value}); return P.back().Value; }
	T& Add(const K& Key) { return Add(Key, T()); }
	T* Find(const K& Key) { for (auto& E : P) if (E.Key == Key) return &E.Value; return nullptr; }
	const T* Find(const K& Key) const { for (auto& E : P) if (E.Key == Key) return &E.Value; return nullptr; }
	T FindRef(const K& Key) const { const T* E = Find(Key); return E ? *E : T(); }
	T& FindOrAdd(const K& Key) { if (T* E = Find(Key)) return *E; return Add(Key); }
	T& FindOrAdd(const K& Key, const T& Default) { if (T* E = Find(Key)) return *E; return Add(Key, Default); }
	bool Contains(const K& Key) const { return Find(Key) != nullptr; }
	int32 Remove(const K& Key) { const auto N = P.size(); P.erase(std::remove_if(P.begin(), P.end(), [&](auto& E) { return E.Key == Key; }), P.end()); return (int32)(N - P.size()); }
	void Reset() { P.clear(); }
	void Empty(int32 = 0) { P.clear(); }
	T& operator[](const K& Key) { return FindOrAdd(Key); }
	const T& operator[](const K& Key) const { return *Find(Key); }
	int32 GetKeys(TArray<K>& Out) const { Out.Reset(); for (auto& E : P) Out.Add(E.Key); return Out.Num(); }
	auto begin() { return P.begin(); }
	auto end() { return P.end(); }
	auto begin() const { return P.begin(); }
	auto end() const { return P.end(); }
};

template <typename T> struct TSet
{
	std::vector<T> S;
	int32 Num() const { return (int32)S.size(); }
	void Add(const T& X) { if (!Contains(X)) S.push_back(X); }
	bool Contains(const T& X) const { return std::find(S.begin(), S.end(), X) != S.end(); }
	int32 Remove(const T& X) { const auto N = S.size(); S.erase(std::remove(S.begin(), S.end(), X), S.end()); return (int32)(N - S.size()); }
	void Reset() { S.clear(); }
	void Empty(int32 = 0) { S.clear(); }
	auto begin() { return S.begin(); }
	auto end() { return S.end(); }
	auto begin() const { return S.begin(); }
	auto end() const { return S.end(); }
};

// ---- strings ----
enum ESearchCase { IgnoreCase, CaseSensitive };
enum ESearchDir { FromStart, FromEnd };
struct FString
{
	std::string S;
	FString() = default;
	FString(const char* C) : S(C ? C : "") {}
	FString(const std::string& In) : S(In) {}
	const char* operator*() const { return S.c_str(); }
	bool IsEmpty() const { return S.empty(); }
	int32 Len() const { return (int32)S.size(); }
	bool operator==(const FString& O) const { return S == O.S; }
	bool operator!=(const FString& O) const { return S != O.S; }
	bool operator==(const char* O) const { return S == O; }
	bool operator!=(const char* O) const { return S != O; }
	bool operator<(const FString& O) const { return S < O.S; }
	FString operator+(const FString& O) const { return FString(S + O.S); }
	FString& operator+=(const FString& O) { S += O.S; return *this; }
	bool StartsWith(const FString& P) const { return S.rfind(P.S, 0) == 0; }
	bool Contains(const FString& P) const { return S.find(P.S) != std::string::npos; }
	FString TrimStartAndEnd() const { return *this; }
	// Real: FString Replace(const TCHAR* From, const TCHAR* To, ESearchCase::Type = IgnoreCase) const
	FString Replace(const char* From, const char* To, ESearchCase = IgnoreCase) const
	{
		std::string Out = S;
		const std::string F(From), T(To);
		if (F.empty()) return FString(Out);
		for (size_t I = Out.find(F); I != std::string::npos; I = Out.find(F, I + T.size())) Out.replace(I, F.size(), T);
		return FString(Out);
	}
	FString ToLower() const { return *this; }
	bool Split(const FString& Sep, FString* L, FString* R, ESearchCase = IgnoreCase, ESearchDir = FromStart) const
	{
		const size_t I = S.find(Sep.S);
		if (I == std::string::npos) return false;
		if (L) *L = FString(S.substr(0, I));
		if (R) *R = FString(S.substr(I + Sep.S.size()));
		return true;
	}
	int32 ParseIntoArray(TArray<FString>& Out, const TCHAR* Delim, bool bCullEmpty = true) const
	{
		Out.Reset();
		const std::string D(Delim);
		size_t Start = 0;
		while (true)
		{
			const size_t I = S.find(D, Start);
			const std::string Part = S.substr(Start, I == std::string::npos ? std::string::npos : I - Start);
			if (!Part.empty() || !bCullEmpty) Out.Add(FString(Part));
			if (I == std::string::npos) break;
			Start = I + D.size();
		}
		return Out.Num();
	}
	template <typename... A> static FString Printf(const TCHAR* Fmt, A&&...) { return FString(Fmt); }
	static FString FromInt(int32 N) { return FString(std::to_string(N)); }
	static FString SanitizeFloat(double V) { return FString(std::to_string(V)); }
};

struct FName
{
	std::string S;
	FName() = default;
	FName(const char* C) : S(C ? C : "") {}
	FName(const FString& F) : S(F.S) {}
	bool IsNone() const { return S.empty() || S == "None"; }
	FString ToString() const { return FString(IsNone() ? std::string("None") : S); }
	bool LexicalLess(const FName& O) const { return S < O.S; }
	bool operator==(const FName& O) const { return S == O.S; }
	bool operator!=(const FName& O) const { return S != O.S; }
	bool operator<(const FName& O) const { return S < O.S; }
};
static const FName NAME_None;

struct FText
{
	FString S;
	static FText FromString(const FString& In) { FText T; T.S = In; return T; }
	static FText FromName(const FName& In) { return FromString(In.ToString()); }
	static FText GetEmpty() { return FText(); }
	const FString& ToString() const { return S; }
	bool IsEmpty() const { return S.IsEmpty(); }
};
#define LOCTEXT(Key, Text) FText::FromString(Text)
#define NSLOCTEXT(Ns, Key, Text) FText::FromString(Text)

struct FCString
{
	static int32 Atoi(const TCHAR* C) { return std::atoi(C); }
	static float Atof(const TCHAR* C) { return (float)std::atof(C); }
};

// ---- maths ----
struct FMath
{
	template <typename T> static T Clamp(T X, T Lo, T Hi) { return X < Lo ? Lo : (X > Hi ? Hi : X); }
	template <typename T> static T Max(T A, T B) { return A > B ? A : B; }
	template <typename T> static T Min(T A, T B) { return A < B ? A : B; }
	template <typename T> static T Abs(T A) { return A < 0 ? -A : A; }
	template <typename T> static T Square(T A) { return A * A; }
	template <typename T, typename U> static T Lerp(const T& A, const T& B, const U& Alpha) { return (T)(A + (B - A) * Alpha); }
	static int32 FloorToInt(float F) { return (int32)std::floor(F); }
	static int32 FloorToInt(double F) { return (int32)std::floor(F); }
	static int32 RoundToInt(double F) { return (int32)std::floor(F + 0.5); }
	static int32 CeilToInt(double F) { return (int32)std::ceil(F); }
	static float Fmod(float X, float Y) { return std::fmod(X, Y); }
	static double Fmod(double X, double Y) { return std::fmod(X, Y); }
	static float Sqrt(float X) { return std::sqrt(X); }
	static double Sqrt(double X) { return std::sqrt(X); }
	static float Exp(float X) { return std::exp(X); }
	static float Pow(float A, float B) { return std::pow(A, B); }
	static float Sin(float X) { return std::sin(X); }
	static float Cos(float X) { return std::cos(X); }
	static float Atan2(float Y, float X) { return std::atan2(Y, X); }
	static float FRand() { return 0.5f; }
	static int32 Rand() { return 0; }
	static int32 RandRange(int32 Lo, int32 Hi) { return Lo + (Hi - Lo) / 2; }
	static float FRandRange(float Lo, float Hi) { return (Lo + Hi) * 0.5f; }
	static bool IsNearlyZero(double X, double Tol = 1e-8) { return std::fabs(X) <= Tol; }
	static bool IsNearlyEqual(double A, double B, double Tol = 1e-8) { return std::fabs(A - B) <= Tol; }
	static double GetMappedRangeValueClamped(const struct FVector2D& In, const struct FVector2D& Out, double V);
	static float FInterpTo(float Cur, float Target, float Dt, float Speed) { return Cur + (Target - Cur) * Clamp(Dt * Speed, 0.f, 1.f); }
};
#ifndef PI
#define PI (3.1415926535897932f)
#endif

struct FVector2D
{
	double X = 0, Y = 0;
	FVector2D() = default;
	FVector2D(double InX, double InY) : X(InX), Y(InY) {}
	static const FVector2D ZeroVector;
	FVector2D operator+(const FVector2D& O) const { return {X + O.X, Y + O.Y}; }
	FVector2D operator-(const FVector2D& O) const { return {X - O.X, Y - O.Y}; }
	FVector2D operator*(double S) const { return {X * S, Y * S}; }
	double Size() const { return std::sqrt(X * X + Y * Y); }
	static double Distance(const FVector2D& A, const FVector2D& B) { return (A - B).Size(); }
};
inline const FVector2D FVector2D::ZeroVector{0, 0};
inline double FMath::GetMappedRangeValueClamped(const FVector2D& In, const FVector2D& Out, double V)
{
	const double T = Clamp((V - In.X) / (In.Y - In.X), 0.0, 1.0);
	return Out.X + (Out.Y - Out.X) * T;
}

struct FRotator;
struct FVector
{
	double X = 0, Y = 0, Z = 0;
	FVector() = default;
	FVector(double InX, double InY, double InZ) : X(InX), Y(InY), Z(InZ) {}
	explicit FVector(double V) : X(V), Y(V), Z(V) {}
	static const FVector ZeroVector;
	static const FVector UpVector;
	FVector operator+(const FVector& O) const { return {X + O.X, Y + O.Y, Z + O.Z}; }
	FVector operator-(const FVector& O) const { return {X - O.X, Y - O.Y, Z - O.Z}; }
	FVector operator*(double S) const { return {X * S, Y * S, Z * S}; }
	FVector operator/(double S) const { return {X / S, Y / S, Z / S}; }
	FVector& operator+=(const FVector& O) { X += O.X; Y += O.Y; Z += O.Z; return *this; }
	bool operator==(const FVector& O) const { return X == O.X && Y == O.Y && Z == O.Z; }
	double Size() const { return std::sqrt(X * X + Y * Y + Z * Z); }
	double Size2D() const { return std::sqrt(X * X + Y * Y); }
	double SizeSquared() const { return X * X + Y * Y + Z * Z; }
	FVector GetSafeNormal() const { const double S = Size(); return S > 0 ? *this / S : FVector(); }
	FVector GetSafeNormal2D() const { const double S = Size2D(); return S > 0 ? FVector(X / S, Y / S, 0) : FVector(); }
	FRotator Rotation() const;
	static double Dist(const FVector& A, const FVector& B) { return (A - B).Size(); }
	static double Dist2D(const FVector& A, const FVector& B) { return (A - B).Size2D(); }
	static double DistSquared(const FVector& A, const FVector& B) { return (A - B).SizeSquared(); }
};
inline const FVector FVector::ZeroVector{0, 0, 0};
inline const FVector FVector::UpVector{0, 0, 1};
inline FVector operator*(double S, const FVector& V) { return V * S; }

struct FRotator
{
	double Pitch = 0, Yaw = 0, Roll = 0;
	FRotator() = default;
	FRotator(double P, double Y, double R) : Pitch(P), Yaw(Y), Roll(R) {}
	static const FRotator ZeroRotator;
};
inline const FRotator FRotator::ZeroRotator{0, 0, 0};
inline FRotator FVector::Rotation() const { return FRotator(0, std::atan2(Y, X) * 180.0 / 3.141592653589793, 0); }

struct FQuat
{
	double X = 0, Y = 0, Z = 0, W = 1;
};

struct FTransform
{
	FVector Location;
	FRotator Rotator;
	FVector Scale = FVector(1, 1, 1);
	FTransform() = default;
	FTransform(const FRotator& R, const FVector& L, const FVector& S = FVector(1, 1, 1)) : Location(L), Rotator(R), Scale(S) {}
	explicit FTransform(const FVector& L) : Location(L) {}
	FVector GetLocation() const { return Location; }
	void SetLocation(const FVector& L) { Location = L; }
	void SetRotation(const FQuat&) {}
	void SetScale3D(const FVector& S) { Scale = S; }
};

struct FIntPoint
{
	int32 X = 0, Y = 0;
	FIntPoint() = default;
	FIntPoint(int32 InX, int32 InY) : X(InX), Y(InY) {}
	static const FIntPoint ZeroValue;
	bool operator==(const FIntPoint& O) const { return X == O.X && Y == O.Y; }
	bool operator!=(const FIntPoint& O) const { return !(*this == O); }
};
inline const FIntPoint FIntPoint::ZeroValue{0, 0};

struct FLinearColor
{
	float R = 0, G = 0, B = 0, A = 1;
};
struct FColor
{
	uint8 R = 0, G = 0, B = 0, A = 255;
	static const FColor Green, Red, Yellow, White;
};
inline const FColor FColor::Green{0, 255, 0, 255};
inline const FColor FColor::Red{255, 0, 0, 255};
inline const FColor FColor::Yellow{255, 255, 0, 255};
inline const FColor FColor::White{255, 255, 255, 255};

struct FGuid
{
	uint32 A = 0, B = 0, C = 0, D = 0;
	static FGuid NewGuid() { return FGuid{1, 2, 3, 4}; }
};

// ---- UObject ----
class UClass;
class UScriptStruct;
class UWorld;
class UObject
{
public:
	virtual ~UObject() = default;
	virtual UWorld* GetWorld() const { return nullptr; }
	FName GetFName() const { return FName(); }
	FString GetName() const { return FString(); }
	UObject* GetOuter() const { return nullptr; }
	virtual void PostInitProperties() {}
	static UClass* StaticClass() { return nullptr; }
};
class UClass : public UObject
{
};
class UScriptStruct : public UObject
{
};
template <typename T> struct TObjectPtr
{
	T* P = nullptr;
	TObjectPtr() = default;
	TObjectPtr(T* In) : P(In) {}
	template <typename U, typename = std::enable_if_t<std::is_convertible_v<U*, T*>>> TObjectPtr(U* In) : P(In) {}
	TObjectPtr& operator=(T* In) { P = In; return *this; }
	T* operator->() const { return P; }
	T& operator*() const { return *P; }
	operator T*() const { return P; }
	T* Get() const { return P; }
	explicit operator bool() const { return P != nullptr; }
};
template <typename T> struct TWeakObjectPtr
{
	T* P = nullptr;
	TWeakObjectPtr() = default;
	TWeakObjectPtr(T* In) : P(In) {}
	T* Get() const { return P; }
	T* operator->() const { return P; }
	bool IsValid() const { return P != nullptr; }
	void Reset() { P = nullptr; }
};
template <typename T> struct TSoftObjectPtr
{
	T* LoadSynchronous() const { return nullptr; }
	T* Get() const { return nullptr; }
	bool IsNull() const { return true; }
	FString ToString() const { return FString(); }
};
template <typename T> struct TSoftClassPtr
{
	UClass* LoadSynchronous() const { return nullptr; }
	bool IsNull() const { return true; }
};
template <typename T> struct TSubclassOf
{
	UClass* C = nullptr;
	TSubclassOf() = default;
	TSubclassOf(UClass* In) : C(In) {}
	UClass* Get() const { return C; }
	operator UClass*() const { return C; }
};
template <typename T> T* NewObject(UObject* Outer = nullptr, UClass* Class = nullptr) { (void)Outer; (void)Class; return nullptr; }
template <typename T> T* Cast(UObject* O) { return dynamic_cast<T*>(O); }
template <typename T> const T* Cast(const UObject* O) { return dynamic_cast<const T*>(O); }
template <typename T> const T* GetDefault() { static T Default; return &Default; }
template <typename T> T* GetMutableDefault() { static T Default; return &Default; }
inline bool IsValid(const UObject* O) { return O != nullptr; }

template <typename F> using TFunction = std::function<F>;
template <typename F> using TFunctionRef = std::function<F>;

// ---- delegates ----
struct FDelegateHandle
{
	uint64 Id = 0;
	bool IsValid() const { return Id != 0; }
	void Reset() { Id = 0; }
};
template <typename... A> struct TMaraStubMulticast
{
	void Broadcast(A... Args) const { (void)sizeof...(Args); }
	template <typename U, typename F> void AddDynamic(U*, F) {}
	template <typename U, typename F> void AddUniqueDynamic(U*, F) {}
	template <typename U, typename F> void RemoveDynamic(U*, F) {}
	void Clear() {}
};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE(Name) struct Name : TMaraStubMulticast<> {};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(Name, T1, N1) struct Name : TMaraStubMulticast<T1> {};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(Name, T1, N1, T2, N2) struct Name : TMaraStubMulticast<T1, T2> {};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(Name, T1, N1, T2, N2, T3, N3) struct Name : TMaraStubMulticast<T1, T2, T3> {};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(Name, T1, N1, T2, N2, T3, N3, T4, N4) struct Name : TMaraStubMulticast<T1, T2, T3, T4> {};

struct FTickerDelegate
{
	std::function<bool(float)> Fn;
	template <typename U> static FTickerDelegate CreateUObject(U* Obj, bool (U::*M)(float))
	{
		FTickerDelegate D;
		D.Fn = [Obj, M](float Dt) { return (Obj->*M)(Dt); };
		return D;
	}
	template <typename U> static FTickerDelegate CreateUObject(U* Obj, bool (U::*M)(float) const)
	{
		FTickerDelegate D;
		D.Fn = [Obj, M](float Dt) { return (Obj->*M)(Dt); };
		return D;
	}
	template <typename F> static FTickerDelegate CreateLambda(F Fn) { FTickerDelegate D; D.Fn = Fn; return D; }
};
