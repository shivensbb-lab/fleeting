// MARA - what the day's random events do to the world, ported 1:1 from mara/sim/effects_sim.py.
//
// A running event makes a circular zone (RadiusKm; 0 = whole map) that can close surfaces, cut visibility and speed,
// raise the fault chance and attract species. After it ends it lingers for LingerMinutes with only its closures and
// fault chance. Yesterday's events count too (rain at 16:00 keeps black cotton shut at 05:30). Plain C++17, checked
// on shared vectors (python mara/sim/make_effects_vectors.py, then unreal/Tests/mara_effects_test.cpp).

#pragma once

#include <algorithm>
#include <cmath>
#include <map>
#include <string>
#include <vector>

#include "MaraTerritory.h"

namespace MaraEffects
{
	enum ESurface : int
	{
		BlackCotton = 1,
		MinorTrack = 2,
		Drift = 4,
		OffRoad = 8
	};

	constexpr double FullStrengthFraction = 0.8;
	constexpr double CloseThreshold = 0.5;

	struct FEffectDef
	{
		double RadiusKm = 0;
		int LingerMinutes = 0;
		int ClosesMask = 0;
		double SpottingMult = 1, DriveSpeedMult = 1, FaultChanceMult = 1;
		std::vector<std::string> AttractSpecies;
		double AttractWeight = 0;
	};

	struct FZone
	{
		int EventIndex = -1;
		bool bRunning = true;  // false = lingering
		double X = 0, Y = 0;
	};

	struct FResult
	{
		int ClosedMask = 0;
		double SpottingMult = 1, DriveSpeedMult = 1, FaultChanceMult = 1;
		std::map<std::string, double> Attract;  // species -> extra density weight (spawn x (1 + weight))
	};

	/** "BlackCotton|MinorTrack" -> mask (unknown names ignored). */
	inline int ParseSurfaces(const std::string& Spec)
	{
		int Mask = 0;
		size_t Start = 0;
		while (Start <= Spec.size())
		{
			size_t End = Spec.find('|', Start);
			if (End == std::string::npos) End = Spec.size();
			const std::string S = Spec.substr(Start, End - Start);
			if (S == "BlackCotton") Mask |= BlackCotton;
			else if (S == "MinorTrack") Mask |= MinorTrack;
			else if (S == "Drift") Mask |= Drift;
			else if (S == "OffRoad") Mask |= OffRoad;
			Start = End + 1;
		}
		return Mask;
	}

	inline double ZoneStrength(double RadiusKm, double Dx, double Dy)
	{
		if (RadiusKm <= 0) return 1.0;
		const double D = std::hypot(Dx, Dy);
		const double Full = RadiusKm * FullStrengthFraction;
		if (D <= Full) return 1.0;
		if (D >= RadiusKm) return 0.0;
		return (RadiusKm - D) / (RadiusKm - Full);
	}

	/** Zones from today's and yesterday's events. Effects[i] belongs to Events[i]; a null entry means no effect. */
	inline std::vector<FZone> ActiveZones(uint32_t Seed, const std::vector<MaraTerritory::FEvent>& Events,
	                                      const std::vector<const FEffectDef*>& Effects, int Day, double Minute,
	                                      int Rank, const std::vector<bool>& AreaOpen,
	                                      const std::vector<std::vector<MaraTerritory::FCell>>& AreaCells,
	                                      int StartDoy = MaraWorld::StartDayOfYear)
	{
		std::vector<FZone> Zones;
		const int Days[2] = {Day - 1, Day};
		const double Offsets[2] = {1440.0, 0.0};
		for (int K = 0; K < 2; ++K)
		{
			if (Days[K] < 1) continue;
			const double M = Minute + Offsets[K];
			for (const MaraTerritory::FEventHit& H :
			     MaraTerritory::EventsForDay(Seed, Events, Days[K], Rank, AreaOpen, AreaCells, StartDoy))
			{
				const FEffectDef* E = Effects[H.EventIndex];
				if (!E || M < H.StartMinute) continue;
				const double End = H.StartMinute + H.Duration;
				if (M < End)
				{
					Zones.push_back({H.EventIndex, true, H.X, H.Y});
				}
				else if (M < End + E->LingerMinutes)
				{
					Zones.push_back({H.EventIndex, false, H.X, H.Y});
				}
			}
		}
		return Zones;
	}

	inline FResult EffectsAt(const std::vector<FZone>& Zones, const std::vector<const FEffectDef*>& Effects, double X,
	                         double Y)
	{
		FResult R;
		for (const FZone& Z : Zones)
		{
			const FEffectDef& E = *Effects[Z.EventIndex];
			const double S = ZoneStrength(E.RadiusKm, X - Z.X, Y - Z.Y);
			if (S <= 0) continue;
			if (S >= CloseThreshold) R.ClosedMask |= E.ClosesMask;
			R.FaultChanceMult *= 1.0 + (E.FaultChanceMult - 1.0) * S;
			if (Z.bRunning)
			{
				R.SpottingMult *= 1.0 + (E.SpottingMult - 1.0) * S;
				R.DriveSpeedMult *= 1.0 + (E.DriveSpeedMult - 1.0) * S;
				for (const std::string& Sp : E.AttractSpecies)
				{
					double& W = R.Attract[Sp];
					W = std::max(W, E.AttractWeight * S);
				}
			}
		}
		return R;
	}
}
