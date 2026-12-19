// Standalone check that MaraTerritory.h (resident territories, world events) matches mara/sim/territory_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -Wall -Wshadow -I unreal/Source/MaraCore/Public
//       unreal/Tests/mara_territory_test.cpp -o /tmp/mara_territory_test   (one line)
//   /tmp/mara_territory_test unreal/Tests
#include "MaraTerritory.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

using namespace MaraTerritory;

static std::vector<std::string> Split(const std::string& S, char Sep)
{
	std::vector<std::string> Out;
	std::string Cur;
	for (char C : S)
	{
		if (C == Sep)
		{
			Out.push_back(Cur);
			Cur.clear();
		}
		else
		{
			Cur += C;
		}
	}
	Out.push_back(Cur);
	return Out;
}

/** "4-4/2-2|5-5/3-3" -> cells (each rectangle expanded). */
static std::vector<FCell> ParseCells(const std::string& Spec)
{
	std::vector<FCell> Out;
	if (Spec.empty()) return Out;
	for (const std::string& Rect : Split(Spec, '|'))
	{
		const std::vector<std::string> CR = Split(Rect, '/');
		const std::vector<std::string> Cs = Split(CR[0], '-'), Rs = Split(CR[1], '-');
		for (int C = std::stoi(Cs[0]); C <= std::stoi(Cs[1]); ++C)
			for (int R = std::stoi(Rs[0]); R <= std::stoi(Rs[1]); ++R) Out.push_back({C, R});
	}
	return Out;
}

int main(int argc, char** argv)
{
	const std::string Dir = argc > 1 ? argv[1] : "unreal/Tests";
	std::ifstream Defs(Dir + "/mara_territory_defs.csv");
	if (!Defs) { std::printf("cannot open defs\n"); return 2; }

	std::vector<std::string> AreaNames;
	std::vector<std::vector<FCell>> AreaCells;
	std::map<std::string, FTerritory> Territories;
	std::vector<FEvent> Events;
	std::map<std::string, int> EventIndex;
	std::string Line;
	while (std::getline(Defs, Line))
	{
		const std::vector<std::string> F = Split(Line, ',');
		if (F[0] == "A")
		{
			AreaNames.push_back(F[1]);
			AreaCells.push_back(ParseCells(F[2]));
		}
		else if (F[0] == "T")
		{
			FTerritory T;
			T.Id = NameId(F[1].c_str());
			T.Cx = std::stod(F[2]); T.Cy = std::stod(F[3]); T.Radius = std::stod(F[4]); T.Roam = std::stod(F[5]);
			T.Presence = std::stod(F[6]); T.KillChance = std::stod(F[7]); T.KillStay = std::stoi(F[8]);
			T.GroupMin = std::stoi(F[9]); T.GroupMax = std::stoi(F[10]);
			T.Peaks = ParsePeaks(F[11]);
			Territories[F[1]] = T;
		}
		else if (F[0] == "E")
		{
			FEvent E;
			E.Name = F[1];
			E.Id = NameId(F[1].c_str());
			E.Chance = std::stod(F[2]);
			if (!F[3].empty())
			{
				const std::vector<std::string> W = Split(F[3], ';');
				E.bHasSeason = true;
				for (int I = 0; I < 12; ++I) E.Season[I] = std::stod(W[I]);
			}
			E.MinRank = std::stoi(F[4]); E.MinDay = std::stoi(F[5]);
			if (!F[6].empty())
			{
				for (const std::string& A : Split(F[6], '|'))
				{
					for (int I = 0; I < static_cast<int>(AreaNames.size()); ++I)
						if (AreaNames[I] == A) E.Areas.push_back(I);
				}
			}
			E.Cells = ParseCells(F[7]);
			E.H0 = std::stoi(F[8]); E.H1 = std::stoi(F[9]); E.Duration = std::stoi(F[10]);
			E.Cooldown = std::stoi(F[11]); E.Priority = std::stoi(F[12]);
			EventIndex[E.Name] = static_cast<int>(Events.size());
			Events.push_back(E);
		}
	}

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
			std::vector<bool> Open(AreaNames.size(), false);
			if (!F[4].empty())
			{
				for (const std::string& A : Split(F[4], '|'))
					for (size_t I = 0; I < AreaNames.size(); ++I)
						if (AreaNames[I] == A) Open[I] = true;
			}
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
