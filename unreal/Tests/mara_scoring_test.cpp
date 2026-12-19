// Standalone check that the C++ port matches the Python model.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_scoring_test.cpp -o /tmp/mara_scoring_test
//   /tmp/mara_scoring_test unreal/Tests/mara_scoring_vectors.csv
#include "MaraScoring.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

using namespace MaraScoring;

int main(int argc, char** argv)
{
	const char* Path = argc > 1 ? argv[1] : "unreal/Tests/mara_scoring_vectors.csv";
	std::ifstream In(Path);
	if (!In) { std::printf("cannot open %s\n", Path); return 2; }
	std::string Line;
	std::getline(In, Line);  // header
	int Rows = 0, Fails = 0;
	auto Check = [&](const char* What, double Got, double Want, int Row)
	{
		if (std::fabs(Got - Want) > 1e-9 * std::max(1.0, std::fabs(Want)))
		{
			if (Fails < 10) std::printf("row %d %s: got %.12g want %.12g\n", Row, What, Got, Want);
			++Fails;
		}
	};
	while (std::getline(In, Line))
	{
		std::vector<double> V;
		std::stringstream SS(Line);
		std::string Cell;
		while (std::getline(SS, Cell, ',')) V.push_back(std::stod(Cell));
		if (V.size() != 44) { std::printf("bad row %d\n", Rows); return 2; }
		const double Sens = V[0], Hab = V[1], MinApp = V[2], Dist = V[3], Noise = V[5], Base = V[6], BMult = V[7];
		const double Hour = V[8], Sat = V[9], TipB = V[10], Fb = V[11], Km = V[12], Rough = V[13], Mud = V[14];
		const double Skip = V[15], Rel = V[16];
		const int Veh = (int)V[4];
		const double Gw = V[17], Bw = V[18], Cp = V[21], Isk = V[22], Iw = V[23], Pw = V[24];
		const bool bFirst = V[19] != 0, bStayed = V[25] != 0;
		const int SeenBefore = (int)V[20], Br = (int)V[30], Fled = (int)V[31];
		const double Gap = V[26], Pat = V[27], Bf = V[28], Fear = V[29], Rain = V[32];

		double Keep = 0;
		const double Stress = DisturbanceStress(Sens, Hab, Dist, MinApp, Veh, Noise);
		const int Outcome = (int)SightingOutcome(Stress, Keep);
		const double Stars = StarsFromSatisfaction(Sat);
		const double Value = SightingValue(Base, BMult, Dist, MinApp, Hour, Keep, Veh);
		Check("breach", IsBreach(Dist, MinApp, Veh) ? 1 : 0, V[33], Rows);
		Check("stress", Stress, V[34], Rows);
		Check("outcome", Outcome, V[35], Rows);
		Check("keep", Keep, V[36], Rows);
		Check("value", Value, V[37], Rows);
		Check("hab_after", HabituationAfter(Hab, Stress), V[38], Rows);
		Check("stars", Stars, V[39], Rows);
		Check("tip", TipUSD(TipB, Stars), V[40], Rows);
		Check("fault", FaultChance(Fb, Km, Rough, Mud, Skip, Rel), V[41], Rows);
		Check("g_sight", GuestSightingDelta(Value, Gw, BMult, Bw, bFirst, SeenBefore, Veh, Cp, Isk, Iw, Pw, bStayed),
		      V[42], Rows);
		Check("g_end", GuestDriveEndDelta(Gap, Pat, Bf, Fear, Br, Iw, Fled, Gw, Noise, Rain), V[43], Rows);
		++Rows;
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
