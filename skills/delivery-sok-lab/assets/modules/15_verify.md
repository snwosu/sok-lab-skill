## Items to verify on first run

- That `splunkOperator.splunkGeneralTerms` is still the right Helm key in the 3.2.0 operator chart (`helm show values splunk/splunk-operator`).
- Pod and service names, which come from the CR names above (`splunk-<cr-name>-<role>-N`).
- NodePort selector labels and the HEC `defaults` keys.
- Whether M4 search heads should use `site0` (docs) or a real site (chart example comments).
- That K3s's bundled containerd and local-path provisioner handle the Splunk pods' fsGroup/volume permissions on your distro.
