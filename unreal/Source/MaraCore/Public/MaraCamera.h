// MARA - first-person camera maths, ported 1:1 from mara/sim/camera_sim.py.
//
// Head bob from walking speed and tiredness, binocular zoom, smoothing that never overshoots, and how far you can
// turn your head seated in the vehicle. Plain C++17, checked on shared vectors (make_camera_vectors.py,
// mara_camera_test.cpp).

#pragma once

#include <algorithm>
#include <cmath>

namespace MaraCamera
{
	constexpr double Pi = 3.14159265358979323846;
	constexpr double WalkRefMps = 1.4;
	constexpr double BobVerticalM = 0.018;
	constexpr double BobLateralM = 0.010;
	constexpr double RunMps = 3.0;
	constexpr double MaxCadenceHz = 3.2;
	constexpr double FatigueBob = 0.6;
	constexpr double BaseFovDeg = 90.0;
	constexpr double SeatedYawDeg = 150.0;
	constexpr double SeatedPitchUpDeg = 70.0;
	constexpr double SeatedPitchDownDeg = 55.0;
	constexpr double StandingPitchDeg = 80.0;

	inline double Radians(double D) { return D * (Pi / 180.0); }
	inline double Degrees(double R) { return R * (180.0 / Pi); }

	// Strides per second (one stride = left + right foot).
	inline double CadenceHz(double SpeedMps)
	{
		if (SpeedMps <= 0.05) return 0.0;
		return std::min(MaxCadenceHz, 0.9 * std::sqrt(SpeedMps / WalkRefMps) + 0.05);
	}

	// Stride phase in radians, kept in [0, 2*pi).
	inline double AdvancePhase(double Phase, double SpeedMps, double Dt)
	{
		return std::fmod(Phase + 2.0 * Pi * CadenceHz(SpeedMps) * Dt, 2.0 * Pi);
	}

	struct FBob
	{
		double Lateral = 0, Vertical = 0;  // metres
	};

	// Vertical dips twice a stride (each footfall), lateral sways once.
	inline FBob BobOffset(double Phase, double SpeedMps, double Fatigue01)
	{
		double S = std::min(SpeedMps / WalkRefMps, 1.0);
		if (SpeedMps > RunMps) S *= 1.0 + 0.5 * std::min((SpeedMps - RunMps) / RunMps, 1.0);
		const double K = S * (1.0 + FatigueBob * std::min(std::max(Fatigue01, 0.0), 1.0));
		return FBob{BobLateralM * K * std::sin(Phase), -BobVerticalM * K * std::fabs(std::sin(Phase))};
	}

	inline double BinocularFov(double BaseFov, double Magnification)
	{
		return Degrees(2.0 * std::atan(std::tan(Radians(BaseFov) / 2.0) / std::max(Magnification, 1.0)));
	}

	// Critically damped spring toward Target (Game Programming Gems 4, 1.10); never overshoots. Updates Velocity.
	inline double SmoothDamp(double Current, double Target, double& Velocity, double SmoothTime, double Dt)
	{
		SmoothTime = std::max(1e-4, SmoothTime);
		const double Omega = 2.0 / SmoothTime;
		const double X = Omega * Dt;
		const double Exp = 1.0 / (1.0 + X + 0.48 * X * X + 0.235 * X * X * X);
		const double Change = Current - Target;
		const double Temp = (Velocity + Omega * Change) * Dt;
		Velocity = (Velocity - Omega * Temp) * Exp;
		double Out = Target + (Change + Temp) * Exp;
		if ((Target - Current > 0.0) == (Out > Target))
		{
			Out = Target;
			Velocity = Dt > 0 ? (Out - Target) / Dt : 0.0;
		}
		return Out;
	}

	inline double Wrap180(double Deg)
	{
		double D = std::fmod(Deg + 180.0, 360.0);
		if (D < 0) D += 360.0;
		return D - 180.0;
	}

	struct FLook
	{
		double Yaw = 0, Pitch = 0;
	};

	// Look relative to the body (or the vehicle's nose when seated), after the limits.
	inline FLook ClampLook(double YawRel, double Pitch, bool bSeated)
	{
		const double Yaw = Wrap180(YawRel);
		if (bSeated)
			return FLook{std::min(std::max(Yaw, -SeatedYawDeg), SeatedYawDeg),
			             std::min(std::max(Pitch, -SeatedPitchDownDeg), SeatedPitchUpDeg)};
		return FLook{Yaw, std::min(std::max(Pitch, -StandingPitchDeg), StandingPitchDeg)};
	}
}  // namespace MaraCamera
