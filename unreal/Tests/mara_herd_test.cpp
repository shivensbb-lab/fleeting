// Standalone check that MaraHerd.h (reactions, steering, gaits) matches mara/sim/herd_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_herd_test.cpp -o /tmp/mara_herd_test
//   /tmp/mara_herd_test unreal/Tests/mara_herd_vectors.csv
#include "MaraHerd.h"
#include "mara_test_defs.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_herd_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
	// Python's hypot rounds differently in the last bit, so 20-step runs are compared to 1e-7
	auto Near = [](double A, double B) { return std::fabs(A - B) <= 1e-7 * std::max(1.0, std::fabs(B)); };
	auto NearYaw = [&](double A, double B) { const double D = std::fabs(A - B); return D <= 1e-6 || std::fabs(D - 360.0) <= 1e-6; };
	std::string Line;
	int Rows = 0, Fails = 0;
	while (std::getline(In, Line))
	{
		if (Line.empty()) continue;
		++Rows;
		const std::vector<std::string> F = Split(Line, ',');
		bool Ok = true;
		if (F[0] == "R")
		{
			Ok = MaraHerd::ReactionState(static_cast<MaraHerd::EState>(std::stoi(F[1])), std::stod(F[2]), std::stod(F[3]),
			                             std::stod(F[4])) == std::stoi(F[5]);
		}
		else if (F[0] == "S")
		{
			const MaraHerd::EState State = static_cast<MaraHerd::EState>(std::stoi(F[1]));
			const std::vector<std::string> Sp = Split(F[2], ':');
			const MaraHerd::FSpeeds S{std::stod(Sp[0]), std::stod(Sp[1]), std::stod(Sp[2]), std::stod(Sp[3])};
			const double Spacing = std::stod(F[3]), Dt = std::stod(F[4]);
			MaraHerd::FAnimal A{std::stod(F[5]), std::stod(F[6]), std::stod(F[7]), std::stod(F[8]), 0.0};
			const double Gx = std::stod(F[9]), Gy = std::stod(F[10]), Tx = std::stod(F[11]), Ty = std::stod(F[12]);
			std::vector<std::pair<double, double>> Nb;
			if (!F[13].empty())
				for (const std::string& E : Split(F[13], ';'))
				{
					const std::vector<std::string> V = Split(E, ':');
					Nb.emplace_back(std::stod(V[0]), std::stod(V[1]));
				}
			const std::vector<std::string> Want = Split(F[14], ';');
			for (size_t I = 0; Ok && I < Want.size(); ++I)
			{
				A = MaraHerd::Step(A, Gx, Gy, Nb, Tx, Ty, State, S, Spacing, Dt);
				const std::vector<std::string> V = Split(Want[I], ':');
				Ok = Near(A.Px, std::stod(V[0])) && Near(A.Py, std::stod(V[1])) && Near(A.Vx, std::stod(V[2])) &&
				     Near(A.Vy, std::stod(V[3])) && NearYaw(A.YawDeg, std::stod(V[4]));
			}
		}
		else
		{
			Ok = MaraHerd::Gait(std::stod(F[1]), std::stod(F[2]), std::stod(F[3]), std::stod(F[4])) == std::stoi(F[5]);
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
