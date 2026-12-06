{{- define "nightwatch.labels" -}}
app.kubernetes.io/part-of: nightwatch
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
nightwatch.io/tenant: {{ .Values.global.tenantId | quote }}
cost-center: nightwatch
{{- end -}}

{{- define "nightwatch.image" -}}
{{- $root := index . 0 -}}{{- $img := index . 1 -}}
{{- if contains "/" $img.repository -}}
{{ $img.repository }}:{{ $img.tag }}
{{- else -}}
{{ $root.Values.global.imageRegistry }}/{{ $img.repository }}:{{ $img.tag }}
{{- end -}}
{{- end -}}

{{/* Pod-level security: restricted Pod Security Standard and OpenShift restricted-v2. */}}
{{- define "nightwatch.podSecurity" -}}
runAsNonRoot: true
{{- if .Values.podSecurity.setRunAsUser }}
runAsUser: {{ .Values.podSecurity.runAsUser }}
runAsGroup: {{ .Values.podSecurity.runAsUser }}
fsGroup: {{ .Values.podSecurity.runAsUser }}
{{- end }}
seccompProfile:
  type: RuntimeDefault
{{- end -}}

{{- define "nightwatch.containerSecurity" -}}
allowPrivilegeEscalation: false
readOnlyRootFilesystem: true
capabilities:
  drop: ["ALL"]
{{- end -}}
