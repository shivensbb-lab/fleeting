// Shared by the MARA parity tests: reads unreal/Tests/mara_territory_defs.csv (areas, territories, events).
#pragma once

#include "MaraTerritory.h"

#include <cstdio>
#include <fstream>
#include <map>
#include <string>
#include <vector>

using namespace MaraTerritory;

inline std::vector<std::string> Split(const std::string& S, char Sep)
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
inline std::vector<FCell> ParseCells(const std::string& Spec)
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

struct FMaraTestDefs
{
	std::vector<std::string> AreaNames;
	std::vector<std::vector<FCell>> AreaCells;
	std::map<std::string, FTerritory> Territories;
	std::vector<FEvent> Events;
	std::map<std::string, int> EventIndex;

	bool Load(const std::string& Dir)
	{
		std::ifstream Defs(Dir + "/mara_territory_defs.csv");
		if (!Defs) { std::printf("cannot open defs\n"); return false; }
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

		return true;
	}

	std::vector<bool> OpenMask(const std::string& Spec) const
	{
		std::vector<bool> Open(AreaNames.size(), false);
		if (Spec.empty()) return Open;
		for (const std::string& A : Split(Spec, '|'))
			for (size_t I = 0; I < AreaNames.size(); ++I)
				if (AreaNames[I] == A) Open[I] = true;
		return Open;
	}
};
