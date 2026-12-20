# Docker interview questions (answer them out loud without notes)

## Fundamentals
1. What is a container, in kernel terms? Name the namespaces.
2. Container vs VM: what's shared, what's isolated, and what are the security implications?
3. Walk through what happens from `docker run nginx` to a running process (CLI → dockerd → containerd → shim → runc).
4. What is OCI? Why did removing dockershim from Kubernetes not break Docker-built images?
5. Image vs container vs layer. What is copy-on-write?
6. Tag vs digest. Why pin digests in production?

## Dockerfile
7. `CMD` vs `ENTRYPOINT`, shell form vs exec form. Which one breaks graceful shutdown, and why?
8. `COPY` vs `ADD`. `ARG` vs `ENV`.
9. How do you shrink a 1 GB image? (multi-stage, slim/distroless, .dockerignore, layer order, single-RUN cleanup)
10. Why does deleting a file in a later layer not reduce image size?
11. How do you pass a secret at build time without it ending up in the image?

## Networking & storage
12. How does `-p 8080:80` work under the hood? (iptables DNAT)
13. Default bridge vs user-defined bridge. Why can containers resolve each other by name on one but not the other?
14. Volume vs bind mount vs tmpfs: when do you use each?
15. Why does `localhost` inside a container not reach the host's database?

## Security (DevSecOps)
16. Give 8 hardening controls for a production container.
17. Why is mounting `/var/run/docker.sock` dangerous? How would you build images in CI without it? (Kaniko, BuildKit rootless, buildah)
18. What does `--privileged` actually turn off?
19. How do you find, prioritize, and fix image CVEs? How do you gate CI without blocking every PR?
20. What is an SBOM and who consumes it? What does Cosign keyless signing prove?
21. How would you make sure only signed images run in a cluster?

## Operations / debugging
22. A container exits with 137. What are the two possible causes, and how do you tell them apart?
23. `docker stop` always takes 10 seconds. Why?
24. `exec /entrypoint.sh: no such file or directory`, but the file exists. Why?
25. Build agents keep running out of disk. What do you do now, and what do you change so it doesn't happen again?
26. How do you debug a distroless container that has no shell?

## AI-era platform questions (2027)
27. How would you containerize and serve an LLM? What resource limits and autoscaling signals matter?
28. What risks come with sending logs to an LLM, and how do you mitigate them?
29. How would you give an AI agent access to Kubernetes safely? (scoped RBAC, MCP tools, approvals, audit logs)
