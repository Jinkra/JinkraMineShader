#define VOLUMETRIC_CLOUDS
#define WATER_REFLECTIONS
#define Variable_Penumbra_Shadows
#define Sky_Brightness 1.0 // [0.5 1.0 2.0]
#define ambient_brightness 1.0 // [0.5 1.0 2.0]
#define Haze_amount 1.0 // [0.0 1.0 2.0]
#define BLOOM_STRENGTH 1.0 // [0.0 1.0 2.0]
#define SATURATION 0.0 // [-1.0 0.0 1.0]
#define SHARPENING 0.35 // [0.0 0.35 1.0]
#define EXPOSURE_MULTIPLIER 1.0 // [0.5 1.0 2.0]
#define CloudLayer0_coverage 0.7 // [0.3 0.7 1.0]
#define CloudLayer0_density 0.5 // [0.1 0.5 1.0]
#define CloudLayer0_height 250 // [100 250 500]
#define Cloud_Speed 1.0 // [0.0 1.0 2.0]
#define TONEMAP ToneMap_AgX_minimal // [ToneMap_AgX_minimal]
#define BLOOMY_FOG 1.5 // [0.0 1.5]
#define sun_illuminance 128000.0 // [64000.0 128000.0]
#define Sun_temp 6300 // [5600 6300]
const int shadowMapResolution = 2048;
