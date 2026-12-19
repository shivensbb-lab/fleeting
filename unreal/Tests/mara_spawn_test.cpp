// Standalone check that MaraSpawn.h (member layout, level of detail, Full budget) matches mara/sim/spawn_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_spawn_test.cpp -o /tmp/mara_spawn_test
//   /tmp/mara_spawn_test unreal/Tests/mara_spawn_vectors.csv
#include "MaraSpawn.h"
#include "mara_test_defs.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_spawn_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
	auto Near = [](double A, double B) { return std::fabs(A - B) <= 1e-9 * std::max(1.0, std::fabs(B)); };
	std::string Line;
	int Rows = 0, Fails = 0;
	while (std::getline(In, Line))
	{
		if (Line.empty()) continue;
		++Rows;
		const std::vector<std::string> F = Split(Line, ',');
		bool Ok = true;
		if (F[0] == "L")
		{
			const std::vector<MaraSpawn::FMember> M = MaraSpawn::MemberOffsets(
				static_cast<uint32_t>(std::stoul(F[1])), static_cast<uint32_t>(std::stoul(F[2])), std::stoi(F[3]),
				std::stoi(F[4]), std::stod(F[5]), static_cast<MaraTerritory::EState>(std::stoi(F[6])));
			const std::vector<std::string> Want = Split(F[7], ';');
			Ok = M.size() == Want.size();
			for (size_t I = 0; Ok && I < M.size(); ++I)
			{
				const std::vector<std::string> V = Split(Want[I], ':');
				Ok = Near(M[I].Dx, std::stod(V[0])) && Near(M[I].Dy, std::stod(V[1])) && Near(M[I].HeadingDeg, std::stod(V[2]));
			}
		}
		else if (F[0] == "D")
		{
			Ok = MaraSpawn::LodFor(std::stod(F[1]), std::stoi(F[2])) == std::stoi(F[3]);
		}
		else
		{
			std::vector<MaraSpawn::FCandidate> C;
			std::vector<int> Want;
			if (F.size() > 2 && !F[2].empty())
			{
				for (const std::string& E : Split(F[2], ';'))
				{
					const std::vector<std::string> V = Split(E, ':');
					C.push_back({V[0], std::stod(V[1]), std::stoi(V[2])});
					Want.push_back(std::stoi(V[3]));
				}
			}
			Ok = MaraSpawn::AssignLods(C, std::stoi(F[1])) == Want;
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
