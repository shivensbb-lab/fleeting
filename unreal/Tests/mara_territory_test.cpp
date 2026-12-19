// Standalone check that MaraTerritory.h (resident territories, world events) matches mara/sim/territory_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -Wall -Wshadow -I unreal/Source/MaraCore/Public
//       unreal/Tests/mara_territory_test.cpp -o /tmp/mara_territory_test   (one line)
//   /tmp/mara_territory_test unreal/Tests
#include "mara_test_defs.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	const std::string Dir = argc > 1 ? argv[1] : "unreal/Tests";
	FMaraTestDefs Defs;
	if (!Defs.Load(Dir)) return 2;
	const auto& Territories = Defs.Territories;
	const auto& Events = Defs.Events;
	const auto& EventIndex = Defs.EventIndex;
	const auto& AreaCells = Defs.AreaCells;
	std::string Line;
	std::ifstream In(Dir + "/mara_territory_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
	int Rows = 0, Fails = 0;
	auto Near = [](double A, double B) { return std::fabs(A - B) <= 1e-9 * std::max(1.0, std::fabs(B)); };
	while (std::getline(In, Line))
	{
		if (Line.empty()) continue;
		++Rows;
		const std::vector<std::string> F = Split(Line, ',');
		const uint32_t Seed = static_cast<uint32_t>(std::stoul(F[1]));
		if (F[0] == "P")
		{
			const FTerritory& T = Territories.at(F[2]);
			const int Day = std::stoi(F[3]);
			const FPos P = State(Seed, T, Day, std::stod(F[4]));
			const bool Ok = static_cast<int>(P.State) == std::stoi(F[5]) && Near(P.X, std::stod(F[6])) &&
			                Near(P.Y, std::stod(F[7])) && GroupSize(Seed, T, Day) == std::stoi(F[8]);
			if (!Ok && ++Fails <= 10)
				std::printf("P mismatch row %d: %s -> state %d (%.12f, %.12f)\n", Rows, Line.c_str(),
				            static_cast<int>(P.State), P.X, P.Y);
		}
		else
		{
			const int Day = std::stoi(F[2]), Rank = std::stoi(F[3]);
			const std::vector<bool> Open = Defs.OpenMask(F[4]);
			const std::vector<FEventHit> Hits = EventsForDay(Seed, Events, Day, Rank, Open, AreaCells);
			bool Ok = static_cast<int>(Hits.size()) == std::stoi(F[5]);
			if (Ok && !Hits.empty())
			{
				const std::vector<std::string> Enc = Split(F[6], ';');
				for (size_t I = 0; I < Hits.size() && Ok; ++I)
				{
					const std::vector<std::string> G = Split(Enc[I], ':');
					const FEventHit& H = Hits[I];
					Ok = H.EventIndex == EventIndex.at(G[0]) && H.StartMinute == std::stoi(G[1]) &&
					     H.Duration == std::stoi(G[2]) && H.Col == std::stoi(G[3]) && H.Row == std::stoi(G[4]) &&
					     Near(H.X, std::stod(G[5])) && Near(H.Y, std::stod(G[6]));
				}
			}
			if (!Ok && ++Fails <= 10) std::printf("D mismatch row %d: %s (got %zu)\n", Rows, Line.c_str(), Hits.size());
		}
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
