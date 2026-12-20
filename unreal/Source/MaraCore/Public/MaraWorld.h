// MARA - open-world rules, ported 1:1 from mara/sim/world_sim.py.
//
// Shiv's rules: money only comes as a monthly salary; areas unlock over time; one vehicle; the day only ends when you
// sleep. Plain C++17 with no Unreal dependency, checked against the Python model on shared vectors
// (python mara/sim/make_world_vectors.py, then unreal/Tests/mara_world_test.cpp).
//
// Time convention: a game day runs from waking to sleeping. Minutes count from 00:00 of the day you woke on, so
// staying up past midnight gives minutes above 1440 (01:00 = 1500). The day index only advances when you sleep.

#pragma once

#include <algorithm>
#include <cmath>

namespace MaraWorld
{
	// ---- clock ----
	constexpr double WakeMinute = 5 * 60 + 30;
	constexpr double EarliestBedMinute = 20 * 60;
	constexpr double LateMinute = 23 * 60;
	constexpr double CollapseMinute = 26 * 60;
	constexpr double CollapseWakeMinute = 8 * 60;

	enum class EActivity : int
	{
		Drive = 0,
		Foot = 1,
		Camp = 2
	};

	/** Shiv: 10 real minutes per game hour (6x real time), whatever you're doing. No fast travel. */
	constexpr double DayLengthRealMinutes = 24 * 10.0;

	/** Game minutes per real minute (6 at the default 240-minute day). The day length is a project setting. */
	inline double TimeScale(EActivity, double RealMinutesPerDay = DayLengthRealMinutes)
	{
		return 1440.0 / std::max(0.1, RealMinutesPerDay);
	}

	// ---- fatigue ----
	constexpr double RecoveryPerHour = 0.14;
	constexpr double CollapseFatigue = 1.0;

	inline double FatiguePerHour(EActivity A)
	{
		switch (A)
		{
		case EActivity::Drive: return 0.06;
		case EActivity::Foot: return 0.07;
		default: return 0.035;
		}
	}

	inline double FatigueAfterAwake(double Fatigue, double Minutes, EActivity A)
	{
		return std::min(1.0, Fatigue + Minutes / 60.0 * FatiguePerHour(A));
	}

	inline bool ShouldCollapse(double Minute, double Fatigue)
	{
		return Minute >= CollapseMinute || Fatigue >= CollapseFatigue;
	}

	inline bool CanGoToBed(double Minute, bool bInBedPlace)
	{
		return bInBedPlace && Minute >= EarliestBedMinute;
	}

	struct FSleepResult
	{
		double WakeMinute = 0;
		double HoursSlept = 0;
		double FatigueAfter = 0;
		bool bMissedMorning = false;
	};

	inline FSleepResult Sleep(double BedMinute, double Fatigue, bool bCollapsed = false)
	{
		FSleepResult R;
		R.WakeMinute = bCollapsed ? CollapseWakeMinute : WakeMinute;
		R.HoursSlept = std::max(0.0, (1440.0 + R.WakeMinute - BedMinute) / 60.0);
		R.FatigueAfter = std::max(0.0, Fatigue - R.HoursSlept * RecoveryPerHour);
		if (R.HoursSlept < 5.0)
		{
			R.FatigueAfter = std::max(R.FatigueAfter, 0.15 * (5.0 - R.HoursSlept));
		}
		R.bMissedMorning = bCollapsed;
		return R;
	}

	inline double Nap(double Fatigue, double Minutes)
	{
		return std::max(0.0, Fatigue - Minutes / 60.0 * RecoveryPerHour * 0.8);
	}

	// Doc 14 §3: the midday nap in your own bed, 11:00-15:00; you wake at 15:15 for tea. Never ends the day or saves.
	constexpr double NapEarliestMinute = 11 * 60;
	constexpr double NapLatestMinute = 15 * 60;
	constexpr double NapWakeMinute = 15 * 60 + 15;

	inline bool CanNap(double Minute, bool bInBedPlace)
	{
		return bInBedPlace && Minute >= NapEarliestMinute && Minute <= NapLatestMinute;
	}

	inline double NapMinutesUntilTea(double Minute)
	{
		return std::max(0.0, NapWakeMinute - Minute);
	}

	inline double SpottingMult(double Fatigue)
	{
		return 1.0 - 0.45 * Fatigue * Fatigue;
	}

	// ---- calendar ----
	constexpr int DaysInMonth[12] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
	constexpr int StartDayOfYear = 226;  // day 1 = Crossing Day = 14 August

	struct FDate
	{
		int YearOffset = 0;
		int Month = 1;       // 1..12
		int DayOfMonth = 1;  // 1..31
		int DayOfYear = 1;   // 1..365
	};

	inline FDate DateFromDay(int DayIndex, int StartDoy = StartDayOfYear)
	{
		const int Total = StartDoy - 1 + (DayIndex - 1);
		FDate D;
		D.YearOffset = Total / 365;
		int Doy0 = Total % 365;
		int M = 0;
		int Before = 0;
		while (Doy0 >= DaysInMonth[M])
		{
			Doy0 -= DaysInMonth[M];
			Before += DaysInMonth[M];
			++M;
		}
		D.Month = M + 1;
		D.DayOfMonth = Doy0 + 1;
		D.DayOfYear = Before + Doy0 + 1;
		return D;
	}

	inline bool IsPayday(int DayIndex, int StartDoy = StartDayOfYear)
	{
		const FDate D = DateFromDay(DayIndex, StartDoy);
		return D.DayOfMonth == DaysInMonth[D.Month - 1];
	}

	// ---- salary (the only money) ----
	/** Shiv: 10,000 KES per park-rule breach, taken off the next salary. */
	constexpr int ParkRuleFineKES = 10000;

	inline int MonthlySalary(double BaseKES, double YearlyRaisePct, int RaiseSteps, int MaxSteps)
	{
		const int Steps = std::max(0, std::min(RaiseSteps, MaxSteps));
		return (int)std::floor(BaseKES * std::pow(1.0 + YearlyRaisePct / 100.0, Steps) / 100.0 + 0.5) * 100;
	}

	struct FPayslip
	{
		int NetPayKES = 0;
		int FinesCarriedKES = 0;
	};

	inline FPayslip Payslip(int SalaryKES, int FinesKES, int CarriedFinesKES = 0)
	{
		const int Owed = FinesKES + CarriedFinesKES;
		return {std::max(0, SalaryKES - Owed), std::max(0, Owed - SalaryKES)};
	}

	// Doc 14 §2: what's left of a payslip after living costs (the lodge gives board and lodging) and the share sent
	// home to your family. The rest is yours to save or spend on your room.
	constexpr int LivingCostsKES = 3000;
	constexpr int DefaultFamilySharePct = 25;

	struct FSpending
	{
		int SentHomeKES = 0;
		int KeptKES = 0;
	};

	inline FSpending SpendingMoney(int NetPayKES, int FamilySharePct = DefaultFamilySharePct, int LivingKES = LivingCostsKES)
	{
		const int After = std::max(0, NetPayKES - LivingKES);
		const int Share = std::max(0, std::min(100, FamilySharePct));
		const int Home = After * Share / 100 / 100 * 100;
		return {Home, After - Home};
	}

	inline bool RaiseEarned(double AvgStars, int SeriousBreaches)
	{
		return AvgStars >= 3.5 && SeriousBreaches == 0;
	}

	inline bool CanSitExam(int DaysInGrade, double AvgStars, int SeriousBreaches, int ReqDays, double ReqStars,
	                       int ReqMaxBreaches)
	{
		return DaysInGrade >= ReqDays && AvgStars >= ReqStars - 1e-9 && SeriousBreaches <= ReqMaxBreaches;
	}

	// ---- areas ----
	constexpr int GridN = 9;
	constexpr double TileSideCm = 779878.5;  // WORLD_TILE_SIDE_M * 100 in build_mara_terrain.py

	/** Landscape-local position (X east, Y south, origin = top-left of tile x0_y0) -> cell. False if off the map. */
	inline bool CellFromLocalCm(double XCm, double YCm, int& OutCol, int& OutRow)
	{
		OutCol = (int)std::floor(XCm / TileSideCm);
		OutRow = (int)std::floor(YCm / TileSideCm);
		return OutCol >= 0 && OutCol < GridN && OutRow >= 0 && OutRow < GridN;
	}

	inline bool AreaOpen(int Rank, int DayIndex, double CommunityGoodwill, int UnlockRank, int UnlockDay,
	                     double UnlockGoodwill)
	{
		return Rank >= UnlockRank && DayIndex >= UnlockDay && CommunityGoodwill >= UnlockGoodwill - 1e-9;
	}

	// ---- wildlife over days ----
	constexpr int HeroRow = 4;
	constexpr double ArrivalShiftMonthsPerRow = 0.2;

	inline double SeasonalWeight(const double Weights12[12], double MonthPos)
	{
		double X = std::fmod(MonthPos - 0.5, 12.0);
		if (X < 0) X += 12.0;
		const int I = (int)std::floor(X);
		const double T = X - I;
		return Weights12[I] * (1 - T) + Weights12[(I + 1) % 12] * T;
	}

	inline double MigrationPresence(double DayOfYear, int Row, const double Weights12[12])
	{
		const double MonthPos = (DayOfYear - 0.5) / 365.0 * 12.0;
		const double W = SeasonalWeight(Weights12, MonthPos + (Row - HeroRow) * ArrivalShiftMonthsPerRow);
		return std::max(0.0, std::min(1.0, W));
	}

	// ---- sun ----
	constexpr double LatDeg = -1.46;
	constexpr double LonDeg = 35.045;
	constexpr double UtcOffsetH = 3.0;

	constexpr double Pi = 3.14159265358979323846;
	inline double Rad(double Degrees) { return Degrees * Pi / 180.0; }
	inline double Deg(double Radians) { return Radians * 180.0 / Pi; }

	/** Approximate solar elevation/azimuth in degrees (azimuth clockwise from north). Good to ~1 degree. */
	inline void SunPosition(double DayOfYear, double ClockHour, double& OutElevation, double& OutAzimuth,
	                        double Lat = LatDeg, double Lon = LonDeg, double UtcOffset = UtcOffsetH)
	{
		const double B = Rad(360.0 / 365.0 * (DayOfYear - 81));
		const double Decl = Rad(23.44) * std::sin(B);
		const double EotMin = 9.87 * std::sin(2 * B) - 7.53 * std::cos(B) - 1.5 * std::sin(B);
		const double SolarHour = ClockHour + (4.0 * (Lon - 15.0 * UtcOffset) + EotMin) / 60.0;
		const double H = Rad(15.0 * (SolarHour - 12.0));
		const double Phi = Rad(Lat);
		const double SinEl = std::sin(Phi) * std::sin(Decl) + std::cos(Phi) * std::cos(Decl) * std::cos(H);
		OutElevation = Deg(std::asin(std::max(-1.0, std::min(1.0, SinEl))));
		const double Az = std::atan2(std::sin(H), std::cos(H) * std::sin(Phi) - std::tan(Decl) * std::cos(Phi));
		OutAzimuth = std::fmod(Deg(Az) + 180.0, 360.0);
		if (OutAzimuth < 0) OutAzimuth += 360.0;
	}

	/** DirectionalLight pitch/yaw for a Landscape with X east, Y south (light points away from the sun). */
	inline void SunLightRotation(double ElevationDeg, double AzimuthDeg, double& OutPitch, double& OutYaw)
	{
		const double A = Rad(AzimuthDeg);
		OutPitch = -ElevationDeg;
		OutYaw = Deg(std::atan2(std::cos(A), -std::sin(A)));
	}
}
