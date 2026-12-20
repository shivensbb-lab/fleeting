// MARA - picking a radio line, ported 1:1 from mara/sim/radio_lines.py (pick_index, BREACH_TRIGGER).
// Plain C++17, checked on shared vectors (make_radio_vectors.py, mara_radio_test.cpp).

#pragma once

#include <vector>

namespace MaraRadioLines
{
	// Indices into EMaraRadioTrigger (same order as radio_lines.TRIGGERS).
	enum ETrigger : int { AfterCurfew = 1, OffRoad = 2, TooCloseToCat = 3, SightingFull = 4, Overstayed = 5 };

	/** Index chosen by weight for a roll in [0, 1); -1 if every weight is zero. Non-positive weights never win. */
	inline int PickIndex(const std::vector<double>& Weights, double Roll)
	{
		double Total = 0.0;
		for (double W : Weights) if (W > 0.0) Total += W;
		if (Total <= 0.0) return -1;
		const double Target = (Roll < 0.0 ? 0.0 : (Roll > 1.0 ? 1.0 : Roll)) * Total;
		double Acc = 0.0;
		int Last = -1;
		for (int I = 0; I < static_cast<int>(Weights.size()); ++I)
		{
			if (Weights[I] <= 0.0) continue;
			Acc += Weights[I];
			Last = I;
			if (Target < Acc) return I;
		}
		return Last;
	}

	/** MaraParkRules::EBreach -> trigger index, or -1 for no breach. */
	inline int TriggerForBreach(int Breach)
	{
		switch (Breach)
		{
		case 1: return AfterCurfew;
		case 2: return OffRoad;
		case 3: return TooCloseToCat;
		case 4: return SightingFull;
		case 5: return Overstayed;
		default: return -1;
		}
	}
}
