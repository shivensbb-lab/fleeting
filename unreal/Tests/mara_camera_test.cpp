// Standalone check that MaraCamera.h (head bob, binoculars, smoothing, look limits) matches mara/sim/camera_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_camera_test.cpp -o /tmp/mara_camera_test
//   /tmp/mara_camera_test unreal/Tests/mara_camera_vectors.csv
#include "MaraCamera.h"
#include "mara_test_defs.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_camera_vectors.csv");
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
		if (F[0] == "B")
		{
			const double Speed = std::stod(F[1]), Fat = std::stod(F[2]), Dt = std::stod(F[3]);
			double Phase = std::stod(F[4]);
			const std::vector<std::string> Want = Split(F[5], ';');
			for (size_t I = 0; Ok && I < Want.size(); ++I)
			{
				Phase = MaraCamera::AdvancePhase(Phase, Speed, Dt);
				const MaraCamera::FBob B = MaraCamera::BobOffset(Phase, Speed, Fat);
				const std::vector<std::string> V = Split(Want[I], ':');
				Ok = Near(Phase, std::stod(V[0])) && Near(B.Lateral, std::stod(V[1])) && Near(B.Vertical, std::stod(V[2]));
			}
		}
		else if (F[0] == "F")
		{
			Ok = Near(MaraCamera::BinocularFov(std::stod(F[1]), std::stod(F[2])), std::stod(F[3]));
		}
		else if (F[0] == "D")
		{
			double X = std::stod(F[1]), V = std::stod(F[3]);
			const double Target = std::stod(F[2]), St = std::stod(F[4]), Dt = std::stod(F[5]);
			const std::vector<std::string> Want = Split(F[6], ';');
			for (size_t I = 0; Ok && I < Want.size(); ++I)
			{
				X = MaraCamera::SmoothDamp(X, Target, V, St, Dt);
				const std::vector<std::string> W = Split(Want[I], ':');
				Ok = Near(X, std::stod(W[0])) && Near(V, std::stod(W[1]));
			}
		}
		else
		{
			const MaraCamera::FLook L = MaraCamera::ClampLook(std::stod(F[1]), std::stod(F[2]), F[3] == "1");
			Ok = Near(L.Yaw, std::stod(F[4])) && Near(L.Pitch, std::stod(F[5]));
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
