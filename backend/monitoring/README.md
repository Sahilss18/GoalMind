Scheduled Monitoring subsystem

Files:
- scheduler.py: Weekly APScheduler runner
- monitor_controller.py: Re-run analysis and compare
- compare_engine.py: Meaningful-change detector
- alert_service.py: Alert payload generator
- storage.py: SQLite-backed monitoring state and history
