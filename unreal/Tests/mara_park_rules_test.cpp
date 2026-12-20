// Standalone check that MaraParkRules.h (curfew, gate times, off-road by zone, busy sightings) matches
// mara/sim/park_rules.py. Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_park_rules_test.cpp -o /tmp/mara_park_rules_test
//   /tmp/mara_park_rules_test unreal/Tests/mara_park_rules_vectors.csv
#include "MaraParkRules.h"
#include "mara_test_defs.h"

#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_park_rules_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
	std::string Line;
	int Rows = 0, Fails = 0;
	while (std::getline(In, Line))
	{
		if (Line.empty()) continue;
		++Rows;
		const std::vector<std::string> F = Split(Line, ',');
		bool Ok = true;
		if (F[0] == "T")
		{
			const int M = std::stoi(F[1]);
			const bool bIn = F[2] == "1";
			Ok = MaraParkRules::MayEnterReserve(M) == (F[3] == "1") && MaraParkRules::IsAfterCurfew(M, bIn) == (F[4] == "1");
		}
		else if (F[0] == "O")
		{
			Ok = MaraParkRules::OffRoadAllowed(F[1] == "1", std::stoi(F[2]), std::stod(F[3]), F[4] == "1") == (F[5] == "1");
		}
		else
		{
			Ok = MaraParkRules::SightingBreach(std::stoi(F[1]), std::stoi(F[2]), std::stod(F[3]), std::stod(F[4]),
			                                   F[5] == "1", F[6] == "1") == std::stoi(F[7]);
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
