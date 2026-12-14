#!/usr/bin/env bash
# Example data for 5 random containers

services=(grafana alertmanager postgres cloudflared netalertx)


for name in "${services[@]}"; do
    logs=$(docker logs "$name" --since 24h 2>&1 | grep -i error | head -5)
    echo -e "$name:\n$logs"
done


# Example data should return something like this
# grafana:
# logger=plugins.update.checker t=2026-12-09T17:23:23.376129929-06:00 level=info msg="flag evaluation succeeded" flag="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}" details="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}"
# logger=plugins.update.checker t=2026-12-09T17:23:23.376192967-06:00 level=info msg="flag evaluation succeeded" flag="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}" details="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}"
# logger=plugins.update.checker t=2026-12-09T17:23:23.376217578-06:00 level=info msg="flag evaluation succeeded" flag="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}" details="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}"
# logger=plugins.update.checker t=2026-12-09T17:23:23.37624343-06:00 level=info msg="flag evaluation succeeded" flag="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}" details="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}"
# logger=plugins.update.checker t=2026-12-09T17:23:23.376264542-06:00 level=info msg="flag evaluation succeeded" flag="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}" details="{Value:false EvaluationDetails:{FlagKey:pluginsAutoUpdate FlagType:bool ResolutionDetail:{Variant:default Reason:STATIC ErrorCode: ErrorMessage: FlagMetadata:map[]}}}"
# alertmanager:
# time=2026-12-09T23:24:21.678Z level=ERROR source=nflog.go:440 msg="Running maintenance failed" component=nflog err="open /alertmanager/nflog.1b88137e8879ff2e: permission denied"
# time=2026-12-09T23:24:21.678Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.75b44fcf5f7116e8: permission denied"
# time=2026-12-09T23:39:21.678Z level=ERROR source=nflog.go:440 msg="Running maintenance failed" component=nflog err="open /alertmanager/nflog.1ec38bc5eac45ae: permission denied"
# time=2026-12-09T23:39:21.678Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.28769cad47725b74: permission denied"
# time=2026-12-09T23:54:21.678Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.4b62dab810522363: permission denied"
# postgres:
# 2026-12-10 13:45:45.746 CST [48417] ERROR:  syntax error at or near "CONSTRAINT" at character 134
# 2026-12-10 13:45:45.977 CST [48417] ERROR:  schema "fp_t" does not exist
# 2026-12-10 13:45:46.004 CST [48417] ERROR:  syntax error at or near "w" at character 96
# 2026-12-10 14:04:24.052 CST [48795] ERROR:  schema "fingerprints" does not exist
# 2026-12-10 14:05:55.392 CST [48838] ERROR:  syntax error at or near "NOT" at character 20
# cloudflared:
# 2026-12-10T03:50:58Z WRN Serve tunnel error error="connection with edge closed" connIndex=2 event=0 ip=<REDACTED>
# 2026-12-10T03:50:58Z ERR failed to serve incoming request error="Error shutting down control stream: rpc: connection closed"
# 2026-12-10T03:50:59Z WRN Connection terminated error="connection with edge closed" connIndex=2
# 2026-12-10T06:58:22Z ERR failed to serve incoming request error="Error shutting down control stream: rpc: connection closed"
# 2026-12-10T06:58:22Z WRN Serve tunnel error error="connection with edge closed" connIndex=3 event=0 ip=<REDACTED>
# netalertx:
# 22:01:02 [PIHOLEAPI] Unexpected auth error: 400 Client Error: Bad Request for url: http://<REDACTED>/admin/api/auth
# 22:02:41 [MAINT] nginx-error.log size BEFORE: 0
# 22:02:41 [MAINT] nginx-error.log already within limit, skipping
# 22:02:41 [MAINT] nginx-error.log size AFTER: 0
# 17:17:43 [DIGSCAN] DEBUG OUTPUT : ;; communications error to <REDACTED>#53: connection refused
