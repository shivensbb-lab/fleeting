// Standalone check that MaraWorld.h (open-world rules) matches mara/sim/world_sim.py.
// Build and run (from the repo root):
//   g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_world_test.cpp -o /tmp/mara_world_test
//   /tmp/mara_world_test unreal/Tests/mara_world_vectors.csv
#include "MaraWorld.h"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

using namespace MaraWorld;

static std::vector<double> ReadRow(const std::string& Line)
{
	std::vector<double> V;
	std::stringstream SS(Line);
	std::string Cell;
	while (std::getline(SS, Cell, ',')) V.push_back(std::stod(Cell));
	return V;
}

int main(int argc, char** argv)
{
	const std::string Path = argc > 1 ? argv[1] : "unreal/Tests/mara_world_vectors.csv";
	std::ifstream WIn(Path.substr(0, Path.size() - 4) + "_migration_weights.csv");
	std::string Line;
	if (!WIn || !std::getline(WIn, Line)) { std::printf("cannot open migration weights\n"); return 2; }
	const std::vector<double> WV = ReadRow(Line);
	if (WV.size() != 12) { std::printf("bad weights\n"); return 2; }
	double Weights[12];
	for (int i = 0; i < 12; ++i) Weights[i] = WV[i];

	std::ifstream In(Path);
	if (!In) { std::printf("cannot open %s\n", Path.c_str()); return 2; }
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
		const std::vector<double> V = ReadRow(Line);
		if (V.size() != 31 + 29) { std::printf("bad row %d (%zu cells)\n", Rows, V.size()); return 2; }
		const double Fatigue = V[0], Minutes = V[1];
		const EActivity Act = (EActivity)(int)V[2];
		const double Minute = V[3], Bed = V[4];
		const bool bCollapsed = V[5] != 0, bInBed = V[6] != 0;
		const int Day = (int)V[7];
		const double Base = V[8], RaisePct = V[9];
		const int Steps = (int)V[10], MaxSteps = (int)V[11], Salary = (int)V[12], Fines = (int)V[13], Carried = (int)V[14];
		const double Stars = V[15];
		const int Breaches = (int)V[16], DaysInGrade = (int)V[17], ReqDays = (int)V[18];
		const double ReqStars = V[19];
		const int ReqBr = (int)V[20];
		const double XCm = V[21], YCm = V[22];
		const int Rank = (int)V[23];
		const double Gw = V[24];
		const int URank = (int)V[25], UDay = (int)V[26];
		const double UGw = V[27], Doy = V[28];
		const int Row = (int)V[29];
		const double Hour = V[30];
		const double* O = &V[31];

		Check("f_awake", FatigueAfterAwake(Fatigue, Minutes, Act), O[0], Rows);
		Check("collapse", ShouldCollapse(Minute, Fatigue), O[1], Rows);
		Check("bed_ok", CanGoToBed(Minute, bInBed), O[2], Rows);
		const FSleepResult S = Sleep(Bed, Fatigue, bCollapsed);
		Check("wake", S.WakeMinute, O[3], Rows);
		Check("hours", S.HoursSlept, O[4], Rows);
		Check("f_after", S.FatigueAfter, O[5], Rows);
		Check("missed", S.bMissedMorning, O[6], Rows);
		Check("nap", Nap(Fatigue, Minutes), O[7], Rows);
		Check("spot", SpottingMult(Fatigue), O[8], Rows);
		const FDate D = DateFromDay(Day);
		Check("year", D.YearOffset, O[9], Rows);
		Check("month", D.Month, O[10], Rows);
		Check("dom", D.DayOfMonth, O[11], Rows);
		Check("doy", D.DayOfYear, O[12], Rows);
		Check("payday", IsPayday(Day), O[13], Rows);
		Check("pay", MonthlySalary(Base, RaisePct, Steps, MaxSteps), O[14], Rows);
		const FPayslip P = Payslip(Salary, Fines, Carried);
		Check("net", P.NetPayKES, O[15], Rows);
		Check("carry", P.FinesCarriedKES, O[16], Rows);
		Check("raise", RaiseEarned(Stars, Breaches), O[17], Rows);
		Check("exam", CanSitExam(DaysInGrade, Stars, Breaches, ReqDays, ReqStars, ReqBr), O[18], Rows);
		int Col = -1, CRow = -1;
		const bool bCell = CellFromLocalCm(XCm, YCm, Col, CRow);
		Check("cell_ok", bCell, O[19], Rows);
		if (bCell)
		{
			Check("col", Col, O[20], Rows);
			Check("row", CRow, O[21], Rows);
		}
		Check("open", AreaOpen(Rank, Day, Gw, URank, UDay, UGw), O[22], Rows);
		Check("mig", MigrationPresence(Doy, Row, Weights), O[23], Rows);
		double El, Az, Pitch, Yaw;
		SunPosition(Doy, Hour, El, Az);
		SunLightRotation(El, Az, Pitch, Yaw);
		Check("el", El, O[24], Rows);
		Check("az", Az, O[25], Rows);
		Check("pitch", Pitch, O[26], Rows);
		Check("yaw", Yaw, O[27], Rows);
		Check("scale", TimeScale(Act), O[28], Rows);
		++Rows;
	}
	// Money and the midday nap (doc 14).
	std::ifstream MIn(Path.substr(0, Path.size() - 4) + "_money.csv");
	if (!MIn) { std::printf("cannot open money vectors\n"); return 2; }
	std::getline(MIn, Line);
	int MoneyRows = 0;
	while (std::getline(MIn, Line))
	{
		const std::vector<double> V = ReadRow(Line);
		if (V.size() != 9) { std::printf("bad money row %d\n", MoneyRows); return 2; }
		const FSpending Sp = SpendingMoney((int)V[0], (int)V[1], (int)V[2]);
		Check("home", Sp.SentHomeKES, V[5], MoneyRows);
		Check("kept", Sp.KeptKES, V[6], MoneyRows);
		Check("can_nap", CanNap(V[3], V[4] != 0), V[7], MoneyRows);
		Check("nap_minutes", NapMinutesUntilTea(V[3]), V[8], MoneyRows);
		++MoneyRows;
	}
	Rows += MoneyRows;
	std::printf("%d vectors, %d mismatches\n", Rows, Fails);
	return Fails == 0 && Rows > 0 && MoneyRows > 0 ? 0 : 1;
}
