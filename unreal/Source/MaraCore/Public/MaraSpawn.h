// MARA - turning resident groups into animals around the player, ported 1:1 from mara/sim/spawn_sim.py.
//
// Members are placed round the group centre from (seed, group, day, member), so an animal is in the same spot when
// you come back. Level of detail by distance with a 10% gap against flicker; Full detail has a budget that goes to
// the nearest members first. Plain C++17, checked on shared vectors (make_spawn_vectors.py, mara_spawn_test.cpp).

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string>
#include <vector>

#include "MaraTerritory.h"

namespace MaraSpawn
{
	constexpr uint32_t SaltMember = 30, SaltHeading = 31;
	constexpr double RestSpread = 0.6, KillSpread = 0.4;
	constexpr double FullM = 300.0, MidM = 2000.0, Hysteresis = 0.1;
	constexpr int FullBudget = 60;

	enum ELod : int
	{
		LodNone = 0,
		LodMid = 1,
		LodFull = 2
	};

	struct FMember
	{
		double Dx = 0, Dy = 0;  // metres from the group centre (X east, Y south)
		double HeadingDeg = 0;
	};

	inline double GroupSpreadM(double SpacingM, int Size, MaraTerritory::EState State)
	{
		const double K = State == MaraTerritory::EState::Resting ? RestSpread
		               : State == MaraTerritory::EState::OnKill  ? KillSpread
		                                                         : 1.0;
		return SpacingM * std::sqrt(static_cast<double>(Size)) * K;
	}

	inline std::vector<FMember> MemberOffsets(uint32_t Seed, uint32_t GroupId, int Day, int Size, double SpacingM,
	                                          MaraTerritory::EState State)
	{
		using MaraTerritory::Hash01;
		using MaraTerritory::U;
		const double Spread = GroupSpreadM(SpacingM, Size, State);
		std::vector<FMember> Out;
		Out.reserve(Size);
		for (int I = 0; I < Size; ++I)
		{
			const double R = Spread * std::sqrt(Hash01({Seed, GroupId, U(Day), SaltMember, U(2 * I)}));
			const double A = 2.0 * MaraWorld::Pi * Hash01({Seed, GroupId, U(Day), SaltMember, U(2 * I + 1)});
			Out.push_back({R * std::cos(A), R * std::sin(A), 360.0 * Hash01({Seed, GroupId, U(Day), SaltHeading, U(I)})});
		}
		return Out;
	}

	inline int LodFor(double DistM, int Prev, double Full = FullM, double Mid = MidM, double Hyst = Hysteresis)
	{
		const double FullOut = Prev == LodFull ? Full * (1 + Hyst) : Full;
		const double MidOut = Prev >= LodMid ? Mid * (1 + Hyst) : Mid;
		if (DistM < FullOut) return LodFull;
		if (DistM < MidOut) return LodMid;
		return LodNone;
	}

	struct FCandidate
	{
		std::string Key;  // stable per member, e.g. "RidgePride#3"
		double DistM = 0;
		int PrevLod = LodNone;
	};

	/** LOD per candidate, in the input order. Full goes to the nearest (ties by key), up to the budget. */
	inline std::vector<int> AssignLods(const std::vector<FCandidate>& Members, int Budget = FullBudget)
	{
		std::vector<size_t> Order(Members.size());
		for (size_t I = 0; I < Order.size(); ++I) Order[I] = I;
		std::sort(Order.begin(), Order.end(), [&](size_t A, size_t B) {
			if (Members[A].DistM != Members[B].DistM) return Members[A].DistM < Members[B].DistM;
			return Members[A].Key < Members[B].Key;
		});
		std::vector<int> Out(Members.size(), LodNone);
		int Used = 0;
		for (size_t I : Order)
		{
			int Lod = LodFor(Members[I].DistM, Members[I].PrevLod);
			if (Lod == LodFull)
			{
				if (Used < Budget) ++Used;
				else Lod = LodMid;
			}
			Out[I] = Lod;
		}
		return Out;
	}
}
