## 10. Acceptance checklist (mirrors the pilot success criteria)

- [ ] Operator pod `Running` with all containers ready (`1/1`); no `license not accepted` errors
- [ ] S1: Standalone `Ready`, `lab` index searchable (100 `lab:test` events from the `makeresults` test in section 9)
- [ ] C3: 3 peers with RF/SF met; SHC captain elected; MC lists all instances
- [ ] M4: peers visible in both sites; SHC connected to the multisite cluster
- [ ] SmartStore objects appear in the MinIO bucket
- [ ] App deployed through App Framework to all peers and SHC members
- [ ] HEC and S2S test events searchable
- [ ] Scale-out: `kubectl -n splunk-c3 patch indexercluster idx1 --type merge -p '{"spec":{"replicas":4}}'`
- [ ] Restart test: delete one indexer pod, it returns and no data is lost
- [ ] S1 restart test: delete `splunk-stdln-standalone-0`, it returns, the `Standalone` is `Ready` and the event count is unchanged (expect downtime during the restart; S1 has no HA, see section 9)
- [ ] M4: stop the pods of one site, searches still return data from the other
