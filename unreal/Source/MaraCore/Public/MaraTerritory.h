// MARA - resident animal territories and random world events, ported 1:1 from mara/sim/territory_sim.py.
//
// Everything is a pure function of (career seed, day, minute): nothing about the animals is saved, yet the same pride
// is in the same place for everyone who asks, and a kill is still there tomorrow. Plain C++17 with no Unreal
// dependency, checked against the Python model on shared vectors (python mara/sim/make_territory_vectors.py, then
// unreal/Tests/mara_territory_test.cpp).
//
// Coordinates are km in the whole-landscape grid frame: X east, Y south, origin = top-left of tile x0_y0.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <string>
#include <utility>
#include <vector>

#include "MaraWorld.h"

namespace MaraTerritory
{
	constexpr double TileSideKm = MaraWorld::TileSideCm / 1e5;
	constexpr double MapSideKm = TileSideKm * MaraWorld::GridN;

	// ---- hashing (all uint32, identical to the Python) ----
	inline uint32_t Mix32(uint32_t X)
	{
		X ^= X >> 16;
		X *= 0x7FEB352Du;
		X ^= X >> 15;
		X *= 0x846CA68Bu;
		X ^= X >> 16;
		return X;
	}

	inline uint32_t HashU32(std::initializer_list<uint32_t> Vals)
	{
		uint32_t H = 0x9E3779B9u;
		for (uint32_t V : Vals)
		{
			H = Mix32(H ^ V);
		}
		return H;
	}

	inline double Hash01(std::initializer_list<uint32_t> Vals) { return HashU32(Vals) / 4294967296.0; }

	/** FNV-1a of an ASCII row name. */
	inline uint32_t NameId(const char* Name)
	{
		uint32_t H = 0x811C9DC5u;
		for (const unsigned char* P = reinterpret_cast<const unsigned char*>(Name); *P; ++P)
		{
			H = (H ^ *P) * 0x01000193u;
		}
		return H;
	}

	inline uint32_t U(int V) { return static_cast<uint32_t>(V); }

	enum : uint32_t
	{
		SaltPresent = 1, SaltRest = 2, SaltRoam = 3, SaltKill = 10, SaltKillSite = 11,
		SaltEvent = 20, SaltEventStart = 21, SaltEventCell = 22, SaltEventSpot = 23
	};

	constexpr double RestCoreFraction = 0.5;
	constexpr int MaxEventsPerDay = 2;
	constexpr int FirstEventDay = 2;  // Crossing Day is scripted

	// ---- territories ----
	struct FPeak
	{
		double H0 = 0, H1 = 0;
	};

	struct FTerritory
	{
		uint32_t Id = 0;
		double Cx = 0, Cy = 0, Radius = 1, Roam = 1, Presence = 1, KillChance = 0;
		int KillStay = 0, GroupMin = 1, GroupMax = 1;
		std::vector<FPeak> Peaks;  // from DT_Fauna.PeakHours of the species
	};

	enum class EState : int
	{
		Absent = 0,
		OnKill = 1,
		Active = 2,
		Resting = 3
	};

	struct FPos
	{
		EState State = EState::Absent;
		double X = 0, Y = 0;
	};

	/** "5-9|16-20" -> {{5,9},{16,20}}. */
	inline std::vector<FPeak> ParsePeaks(const std::string& Spec)
	{
		std::vector<FPeak> Out;
		size_t Start = 0;
		while (Start < Spec.size())
		{
			size_t End = Spec.find('|', Start);
			if (End == std::string::npos) End = Spec.size();
			const std::string Part = Spec.substr(Start, End - Start);
			const size_t Dash = Part.find('-');
			if (Dash != std::string::npos)
			{
				Out.push_back({std::stod(Part.substr(0, Dash)), std::stod(Part.substr(Dash + 1))});
			}
			Start = End + 1;
		}
		return Out;
	}

	inline double ClampMap(double V) { return std::max(0.0, std::min(MapSideKm, V)); }

	inline void DiscPoint(uint32_t Seed, uint32_t Id, int Day, uint32_t Salt, double Cx, double Cy, double Radius,
	                      double& OutX, double& OutY)
	{
		const double R = Radius * std::sqrt(Hash01({Seed, Id, U(Day), Salt, 0u}));
		const double A = 2.0 * MaraWorld::Pi * Hash01({Seed, Id, U(Day), Salt, 1u});
		OutX = ClampMap(Cx + R * std::cos(A));
		OutY = ClampMap(Cy + R * std::sin(A));
	}

	inline bool IsPresent(uint32_t Seed, const FTerritory& T, int Day)
	{
		return Hash01({Seed, T.Id, U(Day), SaltPresent}) < T.Presence;
	}

	inline bool KilledOn(uint32_t Seed, const FTerritory& T, int Day)
	{
		return Day >= 1 && Hash01({Seed, T.Id, U(Day), SaltKill}) < T.KillChance;
	}

	inline void RestSite(uint32_t Seed, const FTerritory& T, int Day, double& X, double& Y)
	{
		DiscPoint(Seed, T.Id, Day, SaltRest, T.Cx, T.Cy, T.Radius * RestCoreFraction, X, Y);
	}

	inline void KillSite(uint32_t Seed, const FTerritory& T, int Day, double& X, double& Y)
	{
		DiscPoint(Seed, T.Id, Day, SaltKillSite, T.Cx, T.Cy, T.Radius, X, Y);
	}

	/** Where the group is at this minute of this day (minutes past 1440 wrap to the small hours). */
	inline FPos State(uint32_t Seed, const FTerritory& T, int Day, double Minute)
	{
		FPos P;
		if (!IsPresent(Seed, T, Day))
		{
			return P;
		}
		for (int K = 0; K < T.KillStay; ++K)
		{
			if (KilledOn(Seed, T, Day - K))
			{
				P.State = EState::OnKill;
				KillSite(Seed, T, Day - K, P.X, P.Y);
				return P;
			}
		}
		double Rx, Ry;
		RestSite(Seed, T, Day, Rx, Ry);
		const double Hour = std::fmod(Minute, 1440.0) / 60.0;
		for (size_t I = 0; I < T.Peaks.size(); ++I)
		{
			const FPeak& W = T.Peaks[I];
			if (W.H0 <= Hour && Hour < W.H1)
			{
				double Ax, Ay;
				DiscPoint(Seed, T.Id, Day, SaltRoam + static_cast<uint32_t>(I), T.Cx, T.Cy, T.Radius, Ax, Ay);
				const double S = std::sin(MaraWorld::Pi * (Hour - W.H0) / (W.H1 - W.H0)) * T.Roam;
				P.State = EState::Active;
				P.X = Rx + (Ax - Rx) * S;
				P.Y = Ry + (Ay - Ry) * S;
				return P;
			}
		}
		P.State = EState::Resting;
		P.X = Rx;
		P.Y = Ry;
		return P;
	}

	inline int GroupSize(uint32_t Seed, const FTerritory& T, int Day)
	{
		const uint32_t Span = static_cast<uint32_t>(T.GroupMax - T.GroupMin + 1);
		return T.GroupMin + static_cast<int>(HashU32({Seed, T.Id, U(Day), SaltPresent, 7u}) % Span);
	}

	// ---- random world events ----
	struct FCell
	{
		int Col = 0, Row = 0;
		bool operator<(const FCell& O) const { return Col != O.Col ? Col < O.Col : Row < O.Row; }
		bool operator==(const FCell& O) const { return Col == O.Col && Row == O.Row; }
	};

	struct FEvent
	{
		std::string Name;  // tie-break when priority and start match
		uint32_t Id = 0;
		double Chance = 0;
		bool bHasSeason = false;
		double Season[12] = {};
		int MinRank = 0, MinDay = FirstEventDay;
		std::vector<int> Areas;    // indices into the area list; empty = any area
		std::vector<FCell> Cells;  // optional limit (e.g. Mara River cells); empty = no limit
		int H0 = 0, H1 = 0, Duration = 0, Cooldown = 0, Priority = 0;
	};

	struct FEventHit
	{
		int EventIndex = -1;
		int StartMinute = 0;
		int Duration = 0;
		int Col = 0, Row = 0;
		double X = 0, Y = 0;
	};

	inline double SeasonWeightOnDay(const double Weights12[12], int DayOfYear)
	{
		return MaraWorld::SeasonalWeight(Weights12, (DayOfYear - 0.5) / 365.0 * 12.0);
	}

	inline double EventChance(const FEvent& E, int Day, int StartDoy = MaraWorld::StartDayOfYear)
	{
		if (!E.bHasSeason) return E.Chance;
		return E.Chance * SeasonWeightOnDay(E.Season, MaraWorld::DateFromDay(Day, StartDoy).DayOfYear);
	}

	inline bool EventRolled(uint32_t Seed, const FEvent& E, int Day, int StartDoy = MaraWorld::StartDayOfYear)
	{
		return Day >= FirstEventDay && Hash01({Seed, E.Id, U(Day), SaltEvent}) < EventChance(E, Day, StartDoy);
	}

	/** Cells of the event's areas (or all areas) that are open, limited to its own Cells if any; sorted. */
	inline std::vector<FCell> EventCells(const FEvent& E, const std::vector<bool>& AreaOpen,
	                                     const std::vector<std::vector<FCell>>& AreaCells)
	{
		std::vector<FCell> Out;
		auto AddArea = [&](int A) {
			if (A < 0 || A >= static_cast<int>(AreaCells.size()) || !AreaOpen[A]) return;
			for (const FCell& C : AreaCells[A])
			{
				if (E.Cells.empty() || std::find(E.Cells.begin(), E.Cells.end(), C) != E.Cells.end())
				{
					Out.push_back(C);
				}
			}
		};
		if (E.Areas.empty())
		{
			for (int A = 0; A < static_cast<int>(AreaCells.size()); ++A) AddArea(A);
		}
		else
		{
			for (int A : E.Areas) AddArea(A);
		}
		std::sort(Out.begin(), Out.end());
		return Out;
	}

	/** The day's events, most important first, at most MaxEventsPerDay. Cooldown uses raw rolls (no history). */
	inline std::vector<FEventHit> EventsForDay(uint32_t Seed, const std::vector<FEvent>& Events, int Day, int Rank,
	                                           const std::vector<bool>& AreaOpen,
	                                           const std::vector<std::vector<FCell>>& AreaCells,
	                                           int StartDoy = MaraWorld::StartDayOfYear)
	{
		std::vector<FEventHit> Hits;
		for (int I = 0; I < static_cast<int>(Events.size()); ++I)
		{
			const FEvent& E = Events[I];
			if (Day < FirstEventDay || Day < E.MinDay || Rank < E.MinRank) continue;
			if (!EventRolled(Seed, E, Day, StartDoy)) continue;
			bool bCooling = false;
			for (int K = 1; K <= E.Cooldown && !bCooling; ++K)
			{
				bCooling = EventRolled(Seed, E, Day - K, StartDoy);
			}
			if (bCooling) continue;
			const std::vector<FCell> Cells = EventCells(E, AreaOpen, AreaCells);
			if (Cells.empty()) continue;
			const FCell C = Cells[HashU32({Seed, E.Id, U(Day), SaltEventCell}) % Cells.size()];
			FEventHit H;
			H.EventIndex = I;
			H.Duration = E.Duration;
			H.Col = C.Col;
			H.Row = C.Row;
			const int Span = (E.H1 - E.H0) * 60;
			H.StartMinute = E.H0 * 60 + static_cast<int>(std::floor(Hash01({Seed, E.Id, U(Day), SaltEventStart}) * Span));
			H.X = (C.Col + 0.25 + 0.5 * Hash01({Seed, E.Id, U(Day), SaltEventSpot, 0u})) * TileSideKm;
			H.Y = (C.Row + 0.25 + 0.5 * Hash01({Seed, E.Id, U(Day), SaltEventSpot, 1u})) * TileSideKm;
			Hits.push_back(H);
		}
		std::sort(Hits.begin(), Hits.end(), [&](const FEventHit& A, const FEventHit& B) {
			const FEvent& EA = Events[A.EventIndex];
			const FEvent& EB = Events[B.EventIndex];
			if (EA.Priority != EB.Priority) return EA.Priority < EB.Priority;
			if (A.StartMinute != B.StartMinute) return A.StartMinute < B.StartMinute;
			return EA.Name < EB.Name;
		});
		if (Hits.size() > static_cast<size_t>(MaxEventsPerDay)) Hits.resize(MaxEventsPerDay);
		return Hits;
	}
}
