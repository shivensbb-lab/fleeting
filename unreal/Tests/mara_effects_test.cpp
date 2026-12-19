// Standalone check that MaraEffects.h (what events do to the world) matches mara/sim/effects_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_effects_test.cpp -o /tmp/mara_effects_test
//   /tmp/mara_effects_test unreal/Tests
#include "MaraEffects.h"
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

	std::map<std::string, MaraEffects::FEffectDef> ByName;
	std::ifstream FxIn(Dir + "/mara_effects_defs.csv");
	if (!FxIn) { std::printf("cannot open effect defs\n"); return 2; }
	std::string Line;
	while (std::getline(FxIn, Line))
	{
		const std::vector<std::string> F = Split(Line, ',');
		MaraEffects::FEffectDef E;
		E.RadiusKm = std::stod(F[2]);
		E.LingerMinutes = std::stoi(F[3]);
		E.ClosesMask = MaraEffects::ParseSurfaces(F[4]);
		E.SpottingMult = std::stod(F[5]);
		E.DriveSpeedMult = std::stod(F[6]);
		E.FaultChanceMult = std::stod(F[7]);
		if (!F[8].empty()) E.AttractSpecies = Split(F[8], '|');
		E.AttractWeight = std::stod(F[9]);
		ByName[F[1]] = E;
	}
	std::vector<const MaraEffects::FEffectDef*> Effects;
	for (const FEvent& E : Defs.Events)
	{
		auto It = ByName.find(E.Name);
		Effects.push_back(It == ByName.end() ? nullptr : &It->second);
	}

	std::ifstream In(Dir + "/mara_effects_vectors.csv");
	if (!In) { std::printf("cannot open vectors\n"); return 2; }
	int Rows = 0, Fails = 0;
	auto Near = [](double A, double B) { return std::fabs(A - B) <= 1e-9 * std::max(1.0, std::fabs(B)); };
	while (std::getline(In, Line))
	{
		if (Line.empty()) continue;
		++Rows;
		const std::vector<std::string> F = Split(Line, ',');
		const uint32_t Seed = static_cast<uint32_t>(std::stoul(F[0]));
		const std::vector<MaraEffects::FZone> Zones = MaraEffects::ActiveZones(
			Seed, Defs.Events, Effects, std::stoi(F[1]), std::stod(F[2]), std::stoi(F[3]), Defs.OpenMask(F[4]),
			Defs.AreaCells);
		const MaraEffects::FResult R = MaraEffects::EffectsAt(Zones, Effects, std::stod(F[5]), std::stod(F[6]));
		bool Ok = R.ClosedMask == std::stoi(F[7]) && Near(R.SpottingMult, std::stod(F[8])) &&
		          Near(R.DriveSpeedMult, std::stod(F[9])) && Near(R.FaultChanceMult, std::stod(F[10]));
		std::vector<std::string> Want;
		if (F.size() > 11 && !F[11].empty()) Want = Split(F[11], ';');
		Ok = Ok && Want.size() == R.Attract.size();
		size_t I = 0;
		for (auto It = R.Attract.begin(); Ok && It != R.Attract.end(); ++It, ++I)
		{
			const std::vector<std::string> KV = Split(Want[I], ':');
			Ok = KV[0] == It->first && Near(It->second, std::stod(KV[1]));
		}
		if (!Ok && ++Fails <= 10)
			std::printf("mismatch row %d: %s -> mask %d spot %.12f speed %.12f fault %.12f attract %zu\n", Rows,
			            Line.c_str(), R.ClosedMask, R.SpottingMult, R.DriveSpeedMult, R.FaultChanceMult, R.Attract.size());
	}
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 ? 0 : 1;
}
