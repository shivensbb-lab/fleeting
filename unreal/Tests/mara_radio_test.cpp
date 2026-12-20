// Standalone check that MaraRadioLines.h matches mara/sim/radio_lines.py. Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public -I unreal/Tests unreal/Tests/mara_radio_test.cpp -o /tmp/mara_radio_test
//   /tmp/mara_radio_test unreal/Tests/mara_radio_vectors.csv
#include "MaraRadioLines.h"
#include "mara_test_defs.h"

#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv)
{
	std::ifstream In(argc > 1 ? argv[1] : "unreal/Tests/mara_radio_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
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
			Ok = MaraRadioLines::TriggerForBreach(std::stoi(F[1])) == std::stoi(F[2]);
		}
		else
		{
			std::vector<double> W;
			if (F.size() > 3 && !F[3].empty())
				for (const std::string& S : Split(F[3], ':')) W.push_back(std::stod(S));
			Ok = MaraRadioLines::PickIndex(W, std::stod(F[1])) == std::stoi(F[2]);
		}
		if (!Ok && ++Fails <= 10) std::printf("mismatch row %d: %.120s\n", Rows, Line.c_str());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
