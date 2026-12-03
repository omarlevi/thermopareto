#!/usr/bin/env python3
"""Generate a real Xcode project for RPOL-BPT7 so it can be opened and run on a device."""
import json, pathlib, shutil, hashlib

root = pathlib.Path(__file__).parent
proj = root / "RPOLBPT7"
src  = proj / "RPOLBPT7"
xc   = proj / "RPOLBPT7.xcodeproj"
assets = src / "Assets.xcassets"
icon_set = assets / "AppIcon.appiconset"
accent = assets / "AccentColor.colorset"

for d in (src, xc, icon_set, accent):
    d.mkdir(parents=True, exist_ok=True)

# Swift sources
shutil.copy(root / "app/Sources/App.swift",  src / "App.swift")
shutil.copy(root / "app/Sources/Data.swift", src / "Data.swift")

# App icon (single 1024 slot — Xcode 14+ generates the rest)
shutil.copy(root / "app/icon/AppIcon1024.png", icon_set / "AppIcon1024.png")
(icon_set / "Contents.json").write_text(json.dumps({
    "images": [{"filename": "AppIcon1024.png", "idiom": "universal",
                "platform": "ios", "size": "1024x1024"}],
    "info": {"author": "xcode", "version": 1}}, indent=2))
(assets / "Contents.json").write_text(json.dumps({"info": {"author": "xcode", "version": 1}}, indent=2))
(accent / "Contents.json").write_text(json.dumps({
    "colors": [{"color": {"color-space": "srgb", "components":
                {"alpha": "1.000", "blue": "0.933", "green": "0.827", "red": "0.133"}},
                "idiom": "universal"}],
    "info": {"author": "xcode", "version": 1}}, indent=2))

def uid(s):
    return hashlib.md5(s.encode()).hexdigest()[:24].upper()

I = {k: uid(k) for k in [
    "proj", "target", "group_root", "group_app", "group_products", "group_frameworks",
    "app_ref", "f_app_swift", "f_data_swift", "f_assets",
    "b_app_swift", "b_data_swift", "b_assets",
    "phase_sources", "phase_resources", "phase_frameworks",
    "cfg_list_proj", "cfg_list_target", "cfg_debug", "cfg_release",
    "cfg_t_debug", "cfg_t_release",
]}

COMMON = """
				ALWAYS_SEARCH_USER_PATHS = NO;
				CLANG_ANALYZER_NONNULL = YES;
				CLANG_ENABLE_MODULES = YES;
				CLANG_ENABLE_OBJC_ARC = YES;
				COPY_PHASE_STRIP = NO;
				ENABLE_STRICT_OBJC_MSGSEND = YES;
				GCC_C_LANGUAGE_STANDARD = gnu17;
				IPHONEOS_DEPLOYMENT_TARGET = 17.0;
				MTL_FAST_MATH = YES;
				SDKROOT = iphoneos;
				SWIFT_VERSION = 5.0;"""

TARGET_COMMON = """
				ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
				ASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME = AccentColor;
				CODE_SIGN_STYLE = Automatic;
				CURRENT_PROJECT_VERSION = 1;
				DEVELOPMENT_TEAM = "";
				ENABLE_PREVIEWS = YES;
				GENERATE_INFOPLIST_FILE = YES;
				INFOPLIST_KEY_CFBundleDisplayName = "RPOL·BPT7";
				INFOPLIST_KEY_UIApplicationSceneManifest_Generation = YES;
				INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents = YES;
				INFOPLIST_KEY_UILaunchScreen_Generation = YES;
				INFOPLIST_KEY_UIStatusBarStyle = UIStatusBarStyleLightContent;
				INFOPLIST_KEY_UISupportedInterfaceOrientations = UIInterfaceOrientationPortrait;
				INFOPLIST_KEY_UIUserInterfaceStyle = Dark;
				LD_RUNPATH_SEARCH_PATHS = (
					"$(inherited)",
					"@executable_path/Frameworks",
				);
				MARKETING_VERSION = 1.0;
				PRODUCT_BUNDLE_IDENTIFIER = edu.dukekunshan.rpolbpt7;
				PRODUCT_NAME = "$(TARGET_NAME)";
				SUPPORTED_PLATFORMS = "iphoneos iphonesimulator";
				SWIFT_EMIT_LOC_STRINGS = YES;
				TARGETED_DEVICE_FAMILY = "1,2";"""

PBX = f"""// !$*UTF8*$!
{{
	archiveVersion = 1;
	classes = {{
	}};
	objectVersion = 56;
	objects = {{

/* Begin PBXBuildFile section */
		{I['b_app_swift']} /* App.swift in Sources */ = {{isa = PBXBuildFile; fileRef = {I['f_app_swift']} /* App.swift */; }};
		{I['b_data_swift']} /* Data.swift in Sources */ = {{isa = PBXBuildFile; fileRef = {I['f_data_swift']} /* Data.swift */; }};
		{I['b_assets']} /* Assets.xcassets in Resources */ = {{isa = PBXBuildFile; fileRef = {I['f_assets']} /* Assets.xcassets */; }};
/* End PBXBuildFile section */

/* Begin PBXFileReference section */
		{I['app_ref']} /* RPOLBPT7.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = RPOLBPT7.app; sourceTree = BUILT_PRODUCTS_DIR; }};
		{I['f_app_swift']} /* App.swift */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = App.swift; sourceTree = "<group>"; }};
		{I['f_data_swift']} /* Data.swift */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = Data.swift; sourceTree = "<group>"; }};
		{I['f_assets']} /* Assets.xcassets */ = {{isa = PBXFileReference; lastKnownFileType = folder.assetcatalog; path = Assets.xcassets; sourceTree = "<group>"; }};
/* End PBXFileReference section */

/* Begin PBXFrameworksBuildPhase section */
		{I['phase_frameworks']} /* Frameworks */ = {{
			isa = PBXFrameworksBuildPhase;
			buildActionMask = 2147483647;
			files = (
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXFrameworksBuildPhase section */

/* Begin PBXGroup section */
		{I['group_root']} = {{
			isa = PBXGroup;
			children = (
				{I['group_app']} /* RPOLBPT7 */,
				{I['group_products']} /* Products */,
			);
			sourceTree = "<group>";
		}};
		{I['group_app']} /* RPOLBPT7 */ = {{
			isa = PBXGroup;
			children = (
				{I['f_app_swift']} /* App.swift */,
				{I['f_data_swift']} /* Data.swift */,
				{I['f_assets']} /* Assets.xcassets */,
			);
			path = RPOLBPT7;
			sourceTree = "<group>";
		}};
		{I['group_products']} /* Products */ = {{
			isa = PBXGroup;
			children = (
				{I['app_ref']} /* RPOLBPT7.app */,
			);
			name = Products;
			sourceTree = "<group>";
		}};
/* End PBXGroup section */

/* Begin PBXNativeTarget section */
		{I['target']} /* RPOLBPT7 */ = {{
			isa = PBXNativeTarget;
			buildConfigurationList = {I['cfg_list_target']} /* Build configuration list for PBXNativeTarget "RPOLBPT7" */;
			buildPhases = (
				{I['phase_sources']} /* Sources */,
				{I['phase_frameworks']} /* Frameworks */,
				{I['phase_resources']} /* Resources */,
			);
			buildRules = (
			);
			dependencies = (
			);
			name = RPOLBPT7;
			productName = RPOLBPT7;
			productReference = {I['app_ref']} /* RPOLBPT7.app */;
			productType = "com.apple.product-type.application";
		}};
/* End PBXNativeTarget section */

/* Begin PBXProject section */
		{I['proj']} /* Project object */ = {{
			isa = PBXProject;
			attributes = {{
				BuildIndependentTargetsInParallel = 1;
				LastSwiftUpdateCheck = 1520;
				LastUpgradeCheck = 1520;
				TargetAttributes = {{
					{I['target']} = {{
						CreatedOnToolsVersion = 15.2;
					}};
				}};
			}};
			buildConfigurationList = {I['cfg_list_proj']} /* Build configuration list for PBXProject "RPOLBPT7" */;
			compatibilityVersion = "Xcode 14.0";
			developmentRegion = en;
			hasScannedForEncodings = 0;
			knownRegions = (
				en,
				Base,
			);
			mainGroup = {I['group_root']};
			productRefGroup = {I['group_products']} /* Products */;
			projectDirPath = "";
			projectRoot = "";
			targets = (
				{I['target']} /* RPOLBPT7 */,
			);
		}};
/* End PBXProject section */

/* Begin PBXResourcesBuildPhase section */
		{I['phase_resources']} /* Resources */ = {{
			isa = PBXResourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
				{I['b_assets']} /* Assets.xcassets in Resources */,
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXResourcesBuildPhase section */

/* Begin PBXSourcesBuildPhase section */
		{I['phase_sources']} /* Sources */ = {{
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
				{I['b_data_swift']} /* Data.swift in Sources */,
				{I['b_app_swift']} /* App.swift in Sources */,
			);
			runOnlyForDeploymentPostprocessing = 0;
		}};
/* End PBXSourcesBuildPhase section */

/* Begin XCBuildConfiguration section */
		{I['cfg_debug']} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{{COMMON}
				DEBUG_INFORMATION_FORMAT = dwarf;
				ENABLE_TESTABILITY = YES;
				GCC_OPTIMIZATION_LEVEL = 0;
				GCC_PREPROCESSOR_DEFINITIONS = (
					"DEBUG=1",
					"$(inherited)",
				);
				ONLY_ACTIVE_ARCH = YES;
				SWIFT_ACTIVE_COMPILATION_CONDITIONS = "DEBUG $(inherited)";
				SWIFT_OPTIMIZATION_LEVEL = "-Onone";
			}};
			name = Debug;
		}};
		{I['cfg_release']} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{{COMMON}
				DEBUG_INFORMATION_FORMAT = "dwarf-with-dsym";
				ENABLE_NS_ASSERTIONS = NO;
				SWIFT_COMPILATION_MODE = wholemodule;
				VALIDATE_PRODUCT = YES;
			}};
			name = Release;
		}};
		{I['cfg_t_debug']} /* Debug */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{{TARGET_COMMON}
			}};
			name = Debug;
		}};
		{I['cfg_t_release']} /* Release */ = {{
			isa = XCBuildConfiguration;
			buildSettings = {{{TARGET_COMMON}
			}};
			name = Release;
		}};
/* End XCBuildConfiguration section */

/* Begin XCConfigurationList section */
		{I['cfg_list_proj']} /* Build configuration list for PBXProject "RPOLBPT7" */ = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{I['cfg_debug']} /* Debug */,
				{I['cfg_release']} /* Release */,
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Release;
		}};
		{I['cfg_list_target']} /* Build configuration list for PBXNativeTarget "RPOLBPT7" */ = {{
			isa = XCConfigurationList;
			buildConfigurations = (
				{I['cfg_t_debug']} /* Debug */,
				{I['cfg_t_release']} /* Release */,
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Release;
		}};
/* End XCConfigurationList section */
	}};
	rootObject = {I['proj']} /* Project object */;
}}
"""

(xc / "project.pbxproj").write_text(PBX)

# scheme so the Run button is populated on first open
sd = xc / "xcshareddata/xcschemes"
sd.mkdir(parents=True, exist_ok=True)
(sd / "RPOLBPT7.xcscheme").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion = "1520" version = "1.7">
   <BuildAction parallelizeBuildables = "YES" buildImplicitDependencies = "YES">
      <BuildActionEntries>
         <BuildActionEntry buildForTesting = "YES" buildForRunning = "YES" buildForProfiling = "YES" buildForArchiving = "YES" buildForAnalyzing = "YES">
            <BuildableReference BuildableIdentifier = "primary" BlueprintIdentifier = "{I['target']}"
               BuildableName = "RPOLBPT7.app" BlueprintName = "RPOLBPT7" ReferencedContainer = "container:RPOLBPT7.xcodeproj">
            </BuildableReference>
         </BuildActionEntry>
      </BuildActionEntries>
   </BuildAction>
   <LaunchAction buildConfiguration = "Debug" selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB" launchStyle = "0"
      useCustomWorkingDirectory = "NO" ignoresPersistentStateOnLaunch = "NO" debugDocumentVersioning = "YES"
      debugServiceExtension = "internal" allowLocationSimulation = "YES">
      <BuildableProductRunnable runnableDebuggingMode = "0">
         <BuildableReference BuildableIdentifier = "primary" BlueprintIdentifier = "{I['target']}"
            BuildableName = "RPOLBPT7.app" BlueprintName = "RPOLBPT7" ReferencedContainer = "container:RPOLBPT7.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </LaunchAction>
   <ProfileAction buildConfiguration = "Release" shouldUseLaunchSchemeArgsEnv = "YES" savedToolIdentifier = ""
      useCustomWorkingDirectory = "NO" debugDocumentVersioning = "YES">
      <BuildableProductRunnable runnableDebuggingMode = "0">
         <BuildableReference BuildableIdentifier = "primary" BlueprintIdentifier = "{I['target']}"
            BuildableName = "RPOLBPT7.app" BlueprintName = "RPOLBPT7" ReferencedContainer = "container:RPOLBPT7.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </ProfileAction>
   <AnalyzeAction buildConfiguration = "Debug"></AnalyzeAction>
   <ArchiveAction buildConfiguration = "Release" revealArchiveInOrganizer = "YES"></ArchiveAction>
</Scheme>
""")

print(f"created {xc}")
for p in sorted(proj.rglob("*")):
    if p.is_file():
        print(f"  {p.relative_to(proj)}")
