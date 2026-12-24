#pragma once
// Owned Hive render bridge. The external GoldSrc SDK remains a build dependency.
struct ref_params_s;
void Hive_Init();
bool Hive_Active();
void Hive_DrawActors();
void Hive_DrawShiftAtmosphere();
void Hive_ApplyCamera(ref_params_s *params);

void Hive_LabTelemetry(ref_params_s *params);

// Native story mouse gate; legacy modes remain enabled.
bool Hive_ArrivalLookAllowed();

// Third-person story view based on native predicted player coordinates.
void Hive_ApplyThirdPerson(ref_params_s *params);
