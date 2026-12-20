// MARA - reserve rules the guide can break, ported 1:1 from mara/sim/park_rules.py.
//
// The evening curfew and gate times, off-road driving by management zone (Maasai Mara National Reserve Management
// Plan 2023-32, ch. 4), and busy sightings (5 vehicles, wait 100 m back, 15 min, 10 in the Mara Triangle, 25 m from
// big cats). Plain C++17, checked on shared vectors (make_park_rules_vectors.py, mara_park_rules_test.cpp).

#pragma once

namespace MaraParkRules
{
	// Same order as EMaraReserveZone and EMaraParkBreach.
	enum EZone : int { ZoneNone, HighUse, LowUse };
	enum EBreach : int { Ok, AfterCurfew, OffRoad, TooCloseToCat, SightingFull, Overstayed };

	constexpr int OpenMin = 6 * 60;
	constexpr int LastEntryMin = 18 * 60 + 30;
	constexpr int CurfewMin = 19 * 60;
	constexpr double MaraRiverZoneM = 1500.0;
	constexpr int MaxAtSighting = 5;
	constexpr double WaitBackM = 100.0;
	constexpr double ViewLimitMin = 15.0;
	constexpr double ViewLimitTriangleMin = 10.0;
	constexpr double MinBigCatM = 25.0;

	inline int DayMinute(int Minute) { return ((Minute % 1440) + 1440) % 1440; }

	/** Gate check: tickets from 06:00, no entry after 18:30. */
	inline bool MayEnterReserve(int Minute)
	{
		const int M = DayMinute(Minute);
		return OpenMin <= M && M <= LastEntryMin;
	}

	/** Still in the reserve at 19:00 or later (or before 06:00). */
	inline bool IsAfterCurfew(int Minute, bool bInReserve)
	{
		const int M = DayMinute(Minute);
		return bInReserve && (M >= CurfewMin || M < OpenMin);
	}

	/** May the vehicle leave the track here? Outside the reserve, the conservancy's own rules apply. */
	inline bool OffRoadAllowed(bool bInReserve, int Zone, double DistToMaraRiverM, bool bApproachingBigCat)
	{
		if (!bInReserve) return true;
		if (DistToMaraRiverM < MaraRiverZoneM) return false;
		if (Zone == LowUse) return bApproachingBigCat;
		return false;
	}

	/** Worst breach for a vehicle at a reserve sighting (closest first), or Ok. */
	inline int SightingBreach(int OthersAtSighting, int OthersWaiting, double MinutesHere, double DistToAnimalM,
	                          bool bBigCat, bool bInTriangle)
	{
		if (bBigCat && DistToAnimalM < MinBigCatM) return TooCloseToCat;
		if (DistToAnimalM >= WaitBackM) return Ok;
		if (OthersAtSighting >= MaxAtSighting) return SightingFull;
		const double Limit = bInTriangle ? ViewLimitTriangleMin : ViewLimitMin;
		if (OthersWaiting > 0 && MinutesHere > Limit) return Overstayed;
		return Ok;
	}
}
