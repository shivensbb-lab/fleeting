// MARA - how the guide's 4x4 deals with the ground, ported 1:1 from mara/sim/vehicle_sim.py.
//
// Grip and drag per surface, what 4-low and the diff lock do, how likely you are to bog down, river fords and the
// speed-limit rule. Chaos Vehicle does the physics; these numbers feed it and the StuckMud / StuckSand fault roll.
// Plain C++17, checked on shared vectors (make_vehicle_vectors.py, mara_vehicle_test.cpp).

#pragma once

#include <algorithm>

namespace MaraVehicle
{
	// Same order as EMaraSurface and EMaraDriveMode.
	enum ESurface : int { Murram, BlackCottonDry, BlackCottonWet, SandLugga, LongGrass, RiverFord, NumSurfaces };
	enum EMode : int { TwoHigh, FourHigh, FourLow };

	struct FSurface
	{
		double Grip, Drag, TopKmh;
		bool bLoose;
	};
	constexpr FSurface Surfaces[NumSurfaces] = {
		{0.85, 1.0, 60.0, false}, {0.80, 1.3, 40.0, false}, {0.35, 3.0, 15.0, true},
		{0.55, 2.2, 25.0, true},  {0.70, 1.6, 30.0, true},  {0.45, 4.0, 7.0, true},
	};
	constexpr double ModeGripOnLoose[3] = {0.70, 1.00, 1.10};
	constexpr double ModeStuckMult[3] = {2.5, 1.0, 0.5};
	constexpr double DiffLockGrip = 0.15;
	constexpr double DiffLockStuckMult = 0.6;
	constexpr double FourLowTopKmh = 30.0;
	constexpr double DiffLockTurnLimit = 0.5;
	constexpr double FordMaxKmh = 7.0;
	constexpr double SpeedToleranceKmh = 5.0;
	constexpr double SpeedingGraceS = 10.0;

	inline double Grip(int S, int Mode, bool bDiffLock)
	{
		double G = Surfaces[S].Grip;
		if (Surfaces[S].bLoose)
		{
			G *= ModeGripOnLoose[Mode];
			if (bDiffLock && Mode != TwoHigh) G += DiffLockGrip;
		}
		return std::min(G, 1.0);
	}

	inline double Drag(int S) { return Surfaces[S].Drag; }

	inline double TopSpeedKmh(int S, int Mode, double VehicleTopKmh)
	{
		const double T = std::min(Surfaces[S].TopKmh, VehicleTopKmh);
		return Mode == FourLow ? std::min(T, FourLowTopKmh) : T;
	}

	inline double StuckMult(int S, int Mode, bool bDiffLock, double SpeedKmh)
	{
		if (!Surfaces[S].bLoose) return 1.0;
		double M = ModeStuckMult[Mode];
		if (bDiffLock && Mode != TwoHigh) M *= DiffLockStuckMult;
		if (SpeedKmh < 5.0)
			M *= 1.5;
		else if (SpeedKmh > 25.0)
			M *= 1.0 + (SpeedKmh - 25.0) / 25.0;
		return M;
	}

	enum EFord : int { FordOk, FordTooDeep, FordTooFast };

	inline EFord FordCheck(double DepthMm, double WadingDepthMm, double SpeedKmh)
	{
		if (DepthMm > WadingDepthMm) return FordTooDeep;
		if (SpeedKmh > FordMaxKmh) return FordTooFast;
		return FordOk;
	}

	// Time over the limit; returns true once, when it first passes the grace time. Slowing down resets it.
	inline bool SpeedingStep(double& TimerS, double SpeedKmh, double LimitKmh, double Dt)
	{
		if (SpeedKmh <= LimitKmh + SpeedToleranceKmh)
		{
			TimerS = 0.0;
			return false;
		}
		const double Old = TimerS;
		TimerS = Old + Dt;
		return Old < SpeedingGraceS && SpeedingGraceS <= TimerS;
	}

	inline double MaxSteer(bool bDiffLock) { return bDiffLock ? DiffLockTurnLimit : 1.0; }
}  // namespace MaraVehicle
