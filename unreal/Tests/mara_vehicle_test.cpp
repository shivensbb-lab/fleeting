// Standalone check that MaraVehicle.h (surfaces, drive modes, bogging down, fords, speeding) matches
// mara/sim/vehicle_sim.py. Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_vehicle_test.cpp -o /tmp/mara_vehicle_test
//   /tmp/mara_vehicle_test unreal/Tests/mara_vehicle_vectors.csv
#include "MaraVehicle.h"
#include "mara_test_defs.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_vehicle_vectors.csv");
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
		if (F[0] == "V")
		{
			const int S = std::stoi(F[1]), Mode = std::stoi(F[2]);
			const bool bLock = F[3] == "1";
			const double Speed = std::stod(F[4]);
			Ok = Near(MaraVehicle::Grip(S, Mode, bLock), std::stod(F[5])) &&
			     Near(MaraVehicle::TopSpeedKmh(S, Mode, 120.0), std::stod(F[6])) &&
			     Near(MaraVehicle::StuckMult(S, Mode, bLock, Speed), std::stod(F[7])) &&
			     Near(MaraVehicle::Drag(S), std::stod(F[8])) &&
			     MaraVehicle::Surfaces[S].bLoose == (S >= MaraVehicle::BlackCottonWet);
		}
		else if (F[0] == "F")
		{
			Ok = MaraVehicle::FordCheck(std::stod(F[1]), std::stod(F[2]), std::stod(F[3])) == std::stoi(F[4]);
		}
		else
		{
			const double Limit = std::stod(F[1]), Dt = std::stod(F[2]);
			double T = 0.0;
			for (const std::string& E : Split(F[3], ';'))
			{
				const std::vector<std::string> V = Split(E, ':');
				const bool B = MaraVehicle::SpeedingStep(T, std::stod(V[0]), Limit, Dt);
				Ok = Ok && Near(T, std::stod(V[1])) && B == (V[2] == "1");
			}
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
