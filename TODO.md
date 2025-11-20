# BlackNode Project TODO List

## Phase 1: Analysis and Fixes
- [ ] Analyze current container setup in docker-compose.unified.yml for any remaining communication issues
- [ ] Check Dockerfiles (backend and blacknode-helper) for any git-related commands or links and remove them
- [ ] Verify environment variables and dependencies in compose file
- [ ] Ensure all containers can connect to Docker Desktop for GUI management

## Phase 2: Rebuild and Start Containers
- [ ] Stop any running containers
- [ ] Rebuild all containers using docker-compose.unified.yml
- [ ] Start all containers and verify they appear in Docker Desktop
- [ ] Check health checks for all services (rabbitmq, redis, neo4j, postgres, backend, etc.)

## Phase 3: Testing
- [ ] Run backend unit tests (pytest in backend/tests/)
- [ ] Test API endpoints using Postman or curl (e.g., /, /execute, /intent, /planner)
- [ ] Test agent communication via RabbitMQ (run integration tests)
- [ ] Verify inter-container communication (backend to databases, MQ)
- [ ] Test VS Code extension (blacknodehelper) functionality

## Phase 4: Final Verification
- [ ] Ensure all tests pass
- [ ] Verify system stability and performance
- [ ] Document any remaining issues or improvements needed
