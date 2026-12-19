// MARA core gameplay module: data rows, scoring maths, sightings, guests, radio, vehicle state.
using UnrealBuildTool;

public class MaraCore : ModuleRules
{
	public MaraCore(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "DeveloperSettings" });
	}
}
