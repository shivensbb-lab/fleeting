// MARA - close-up herd behaviour (Full level of detail), ported 1:1 from mara/sim/herd_sim.py.
//
// How each animal reacts to the vehicle and to people on foot (doc 15 reactions, DT_Fauna distances), and one
// steering step: walk to its spot, keep its spacing, move off or flee with the group, or charge. The animation
// blueprint reads the state and speed. Plain C++17, checked on shared vectors (make_herd_vectors.py,
// mara_herd_test.cpp).

#pragma once

#include <algorithm>
#include <cmath>
#include <tuple>
#include <utility>
#include <vector>

namespace MaraHerd
{
	// Same order as EMaraAnimalReaction: later = more severe.
	enum EState : int
	{
		Calm = 0,
		Watch = 1,
		MoveOff = 2,
		Flee = 3,
		MockCharge = 4,
		Charge = 5
	};

	constexpr double FastApproachMps = 8.0;
	constexpr double WarnFraction = 0.5;
	constexpr double BluffEndFraction = 0.25;
	constexpr double EscalateFraction = 0.35;
	constexpr double ArriveM = 0.5;
	constexpr double SeparationWeight = 1.5;
	constexpr double CohesionWeight = 0.5;
	constexpr double Pi = 3.14159265358979323846;

	struct FSpeeds
	{
		double Walk = 0, Trot = 0, Run = 0, Sprint = 0;
	};

	struct FAnimal
	{
		double Px = 0, Py = 0, Vx = 0, Vy = 0, YawDeg = 0;
	};

	// What an animal does about one threat. Reaction: the species' vehicle or foot reaction; AlertM: DT_Fauna
	// FlightDistanceVehicle_m or AlertDistanceOnFoot_m; ClosingMps > 0 when the threat is approaching.
	inline EState ReactionState(EState Reaction, double DistM, double AlertM, double ClosingMps = 0.0)
	{
		const double Eff = AlertM * (1.0 + 0.5 * std::min(1.0, std::max(0.0, ClosingMps) / FastApproachMps));
		if (Reaction == Calm || DistM >= Eff) return Calm;
		if (Reaction == MockCharge || Reaction == Charge)
		{
			if (DistM >= WarnFraction * Eff) return Watch;  // the warning comes first
			if (Reaction == MockCharge && DistM < BluffEndFraction * Eff) return MoveOff;  // bluff over
			return Reaction;
		}
		if (DistM < EscalateFraction * Eff && (Reaction == Watch || Reaction == MoveOff))
			return static_cast<EState>(Reaction + 1);
		return Reaction;
	}

	inline EState Combine(EState A, EState B) { return A > B ? A : B; }

	inline double StateSpeed(EState State, const FSpeeds& S)
	{
		switch (State)
		{
		case Watch: return 0.0;
		case MoveOff: return std::min(S.Trot, S.Walk * 1.3);
		case Flee:
		case MockCharge: return S.Run;
		case Charge: return S.Sprint;
		default: return S.Walk;
		}
	}

	inline std::pair<double, double> Norm(double X, double Y)
	{
		const double D = std::hypot(X, Y);
		return D > 1e-9 ? std::make_pair(X / D, Y / D) : std::make_pair(0.0, 0.0);
	}

	// One steering step. Neighbours: the rest of the group (x, y). The threat point is the one that set the state.
	inline FAnimal Step(FAnimal A, double GoalX, double GoalY, const std::vector<std::pair<double, double>>& Neighbours,
	                    double ThreatX, double ThreatY, EState State, const FSpeeds& S, double SpacingM, double Dt)
	{
		double Speed = StateSpeed(State, S);
		double Dx = 0, Dy = 0;
		if (State == Calm)
		{
			const double Gx = GoalX - A.Px, Gy = GoalY - A.Py;
			const double Dist = std::hypot(Gx, Gy);
			if (Dist > ArriveM)
			{
				std::tie(Dx, Dy) = Norm(Gx, Gy);
				Speed = std::min(Speed, Dist);
			}
			else
			{
				Speed = 0.0;
			}
		}
		else if (State == MoveOff || State == Flee)
		{
			auto [Ax, Ay] = Norm(A.Px - ThreatX, A.Py - ThreatY);
			if (!Neighbours.empty())
			{
				double Cx = 0, Cy = 0;
				for (const auto& N : Neighbours) Cx += N.first;
				for (const auto& N : Neighbours) Cy += N.second;
				Cx /= static_cast<double>(Neighbours.size());
				Cy /= static_cast<double>(Neighbours.size());
				const auto [Kx, Ky] = Norm(Cx - A.Px, Cy - A.Py);
				Ax += CohesionWeight * Kx;
				Ay += CohesionWeight * Ky;
			}
			std::tie(Dx, Dy) = Norm(Ax, Ay);
		}
		else if (State == MockCharge || State == Charge)
		{
			std::tie(Dx, Dy) = Norm(ThreatX - A.Px, ThreatY - A.Py);
		}
		double Sx = 0, Sy = 0;
		if (State != MockCharge && State != Charge)
		{
			for (const auto& N : Neighbours)
			{
				const double Ox = A.Px - N.first, Oy = A.Py - N.second;
				const double D = std::hypot(Ox, Oy);
				if (D > 1e-6 && D < SpacingM)
				{
					const double K = (SpacingM - D) / SpacingM;
					Sx += Ox / D * K;
					Sy += Oy / D * K;
				}
			}
		}
		const double WalkFloor = std::max(S.Walk, 0.5);
		const double WantX = Dx * Speed + SeparationWeight * Sx * WalkFloor;
		const double WantY = Dy * Speed + SeparationWeight * Sy * WalkFloor;
		const double AMax = (State >= Flee ? 6.0 : 2.0) * Dt;
		double Ex = WantX - A.Vx, Ey = WantY - A.Vy;
		const double E = std::hypot(Ex, Ey);
		if (E > AMax)
		{
			Ex = Ex / E * AMax;
			Ey = Ey / E * AMax;
		}
		A.Vx += Ex;
		A.Vy += Ey;
		const double Top = std::max(Speed, WalkFloor * SeparationWeight);
		const double V = std::hypot(A.Vx, A.Vy);
		if (V > Top)
		{
			A.Vx = A.Vx / V * Top;
			A.Vy = A.Vy / V * Top;
		}
		A.Px += A.Vx * Dt;
		A.Py += A.Vy * Dt;
		if (State == Watch)
			A.YawDeg = std::atan2(ThreatY - A.Py, ThreatX - A.Px) * (180.0 / Pi);
		else if (std::hypot(A.Vx, A.Vy) > 0.05)
			A.YawDeg = std::atan2(A.Vy, A.Vx) * (180.0 / Pi);
		return A;
	}

	// Which gait the animation blends toward: 0 idle, 1 walk, 2 trot, 3 run/gallop, 4 sprint.
	inline int Gait(double SpeedMps, double Walk, double Trot, double Run)
	{
		if (SpeedMps < 0.1) return 0;
		if (SpeedMps <= (Walk + Trot) / 2) return 1;
		if (SpeedMps <= (Trot + Run) / 2) return 2;
		if (SpeedMps <= Run * 1.05) return 3;
		return 4;
	}
}  // namespace MaraHerd
