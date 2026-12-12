# BugSquadLauncher --- QA Feature Checklist

> **Project constraint:** BugSquadLauncher is built with **Python and
> QML only**. Keep application logic, data collection, integrations, and
> services in Python. Use QML for the interface. Do not introduce React,
> web frontends, or JavaScript-based application services.

Use this document as the feature backlog. Check items off as they are
implemented, tested, and ready to use.

## Existing Features

-   [x] **Game Library**
    -   [x] Register standalone executable files
    -   [x] Import installed Steam games
    -   [x] Import installed Epic Games
    -   [x] Add and manage cover artwork
    -   [x] Create launch profiles for standalone games
    -   [x] Launch games through their store clients
    -   [x] Track game process IDs
    -   [x] Track play sessions and playtime
-   [x] **Dashboard**
    -   [x] Display system performance
    -   [x] Return to the most recently played game
-   [x] **Hardware**
    -   [x] Display CPU utilization, temperature, clock, and memory
        readings where supported
    -   [x] Display GPU utilization, temperature, clock, and memory
        readings where supported
    -   [x] Display system memory usage
    -   [x] Clearly identify unsupported sensors
-   [x] **Performance**
    -   [x] Review recent CPU, memory, and GPU utilization
    -   [x] Load PresentMon CSV files
    -   [x] Display an FPS heatmap
    -   [x] Calculate average FPS
    -   [x] Calculate 1% low FPS
-   [x] **Diagnostics**
    -   [x] Select one or more game log files
    -   [x] Monitor appended log entries
    -   [x] Search log contents
    -   [x] Filter entries by severity
    -   [x] Remember selected log paths locally
-   [x] **Bug Reports**
    -   [x] Create structured bug reports
    -   [x] Update report status
    -   [x] Preview reports as Markdown
    -   [x] Export reports as Markdown files
-   [x] **Settings**
    -   [x] Configure local session-saving preferences
-   [x] **Self-updates**
    -   [x] Check GitHub Releases for updates in packaged Windows builds
    -   [x] Download the latest launcher
    -   [x] Verify the downloaded update
    -   [x] Restart into the updated version

------------------------------------------------------------------------

## Milestone 001 --- Session Intelligence

**Goal:** Make each game session a central record that can connect
performance data, logs, crashes, screenshots, and bug reports.

### Session Timeline

-   [x] Create a unified timeline for each game session
-   [x] Record game launch time
-   [x] Record game exit time and total duration
-   [x] Record process ID and process exit code
-   [x] Record normal exits separately from unexpected exits
-   [x] Add timestamped events to the timeline
-   [x] Allow users to add manual notes to a session
-   [ ] Open a session's related reports, logs, and performance data

### Automatic Crash Detection

-   [x] Detect when a tracked game process exits unexpectedly
-   [x] Capture process exit code when available
-   [x] Record the time of the crash or unexpected exit
-   [x] Associate the event with the correct game session
-   [x] Create a crash event without automatically submitting a bug
    report
-   [x] Allow the user to turn a crash event into a bug report

### QA Markers

-   [x] Add a configurable global hotkey for creating a QA marker
-   [x] Record the marker timestamp against the active session
-   [x] Allow a short note to be added to a marker
-   [x] Display markers on the session timeline
-   [ ] Link markers to screenshots, logs, and performance data when
    available

### Environment Snapshots

-   [x] Capture Windows version and build
-   [x] Capture CPU model and core/thread counts
-   [x] Capture GPU model and driver version
-   [x] Capture installed system memory
-   [x] Capture display resolution and refresh rate
-   [x] Capture relevant launcher and game version information
-   [x] Save a snapshot with each session
-   [x] Allow users to review and export a snapshot

### Automatic Bug Report Attachments

-   [x] Attach the related game session
-   [x] Attach environment snapshot
-   [ ] Attach selected log excerpts
-   [ ] Attach performance data when available
-   [x] Attach crash details when available
-   [x] Let users review attachments before exporting or sharing
-   [x] Avoid collecting unrelated personal files or data

------------------------------------------------------------------------

## Milestone 002 --- Performance Lab

**Goal:** Turn raw performance readings into useful information for
investigating stutters and performance regressions.

### Live Monitoring

-   [ ] Display live FPS while a supported game is running
-   [ ] Display frame-time readings
-   [ ] Display CPU utilization
-   [ ] Display GPU utilization
-   [ ] Display RAM usage
-   [ ] Display VRAM usage
-   [ ] Display CPU and GPU temperatures when supported
-   [ ] Allow monitoring intervals to be configured
-   [ ] Save telemetry against the active session

### Frame-Time Analysis

-   [ ] Display frame-time graphs
-   [ ] Calculate average FPS
-   [ ] Calculate 1% low FPS
-   [ ] Calculate 0.1% low FPS
-   [ ] Display frame-time percentiles
-   [ ] Identify unusually long frames
-   [ ] Highlight potential stutter events
-   [ ] Allow users to inspect a selected time range

### Hardware and Performance Events

-   [ ] Detect configurable CPU utilization thresholds
-   [ ] Detect configurable GPU utilization thresholds
-   [ ] Detect configurable temperature thresholds
-   [ ] Detect possible thermal throttling where reliable data is
    available
-   [ ] Track RAM and VRAM usage growth during a session
-   [ ] Display hardware events on the session timeline
-   [ ] Clearly distinguish measured facts from possible causes

### Session Comparison

-   [ ] Compare two sessions of the same game
-   [ ] Compare average FPS and frame-time metrics
-   [ ] Compare 1% and 0.1% lows
-   [ ] Compare CPU, GPU, RAM, and VRAM usage
-   [ ] Show game version and environment differences
-   [ ] Export a comparison summary

### Benchmark Profiles

-   [ ] Create named benchmark profiles
-   [ ] Store notes and test instructions in a profile
-   [ ] Allow users to select a game and profile before testing
-   [ ] Record results against the profile
-   [ ] Compare results from repeated runs

------------------------------------------------------------------------

## Milestone 003 --- Advanced Diagnostics

**Goal:** Make it easier to find the cause of a problem by bringing
relevant diagnostic information together.

### Log Analysis

-   [ ] Add configurable log parsing rules
-   [ ] Support common timestamp formats
-   [ ] Support configurable severity mappings
-   [ ] Highlight errors and warnings
-   [ ] Filter logs by time range
-   [ ] Search across multiple selected log files
-   [ ] Associate log entries with session timeline events
-   [ ] Export filtered log excerpts

### Windows Diagnostics

-   [ ] Read relevant Windows Application event log entries
-   [ ] Filter events by game executable or process where possible
-   [ ] Associate relevant events with a game session
-   [ ] Display event source, ID, timestamp, and message
-   [ ] Handle unavailable permissions gracefully

### Crash Analysis

-   [ ] Collect available crash and application error details
-   [ ] Identify the affected executable
-   [ ] Record exception or fault information when available
-   [ ] Link crash information to Windows event records
-   [ ] Link crash information to game logs
-   [ ] Export a crash summary for a bug report

### Game Version Tracking

-   [ ] Record executable file version when available
-   [ ] Record file modification information
-   [ ] Allow users to enter a manual build identifier
-   [ ] Track the version used for each session
-   [ ] Show version changes between sessions
-   [ ] Warn when a report does not identify the tested build

### Regression Detection

-   [ ] Choose a baseline session or benchmark result
-   [ ] Compare a newer run against the baseline
-   [ ] Configure acceptable performance thresholds
-   [ ] Flag meaningful performance regressions
-   [ ] Show the measurements behind each warning
-   [ ] Avoid labeling normal measurement variation as a confirmed
    regression

------------------------------------------------------------------------

## Milestone 004 --- QA Automation

**Goal:** Support repeatable testing instead of relying entirely on
informal play sessions.

### Test Plans

-   [ ] Create named test plans
-   [ ] Add test objectives and instructions
-   [ ] Organize tests by game, feature, or release
-   [ ] Save test plans locally
-   [ ] Associate test plans with game versions
-   [ ] Track test plan progress

### Test Cases and Checklists

-   [ ] Create reusable test cases
-   [ ] Add step-by-step reproduction or verification instructions
-   [ ] Mark cases as Pass, Fail, Blocked, or Not Run
-   [ ] Add notes and attachments to a test result
-   [ ] Link failed cases to bug reports
-   [ ] Export test results as Markdown

### Repeatable Test Runs

-   [ ] Start a test run from a selected test plan
-   [ ] Record the game version and environment
-   [ ] Track completed and failed test cases
-   [ ] Associate the run with a game session
-   [ ] Generate a test run summary
-   [ ] Compare results across builds

------------------------------------------------------------------------

## Milestone 005 --- Team QA Infrastructure

**Goal:** Make BugSquadLauncher useful for a group of testers and
developers.

> This milestone may require a separate server or service. Keep the
> desktop application itself Python/QML-based. Treat networking and
> server infrastructure as a separate, optional project.

### Shared Reports

-   [ ] Define a shareable bug report format
-   [ ] Allow reports to be exported as a portable package
-   [ ] Support importing a report package
-   [ ] Preserve attachments and environment information
-   [ ] Detect likely duplicate reports
-   [ ] Keep local reports usable without an account or network
    connection

### Team Workflow

-   [ ] Support tester identities
-   [ ] Assign reports to team members
-   [ ] Add comments and status history
-   [ ] Track report ownership
-   [ ] Track report resolution and verification
-   [ ] Filter reports by game, build, severity, and status

### Build and Test Campaigns

-   [ ] Organize testing around a game build or release
-   [ ] Associate test plans with a campaign
-   [ ] Track which builds each tester used
-   [ ] Summarize test coverage and results
-   [ ] Show unresolved issues for a campaign

### QA Analytics

-   [ ] Show reports by severity and category
-   [ ] Show crash frequency by game version
-   [ ] Show common failure areas
-   [ ] Show test case pass/fail rates
-   [ ] Show performance trends across builds
-   [ ] Export campaign summaries

------------------------------------------------------------------------

## Additional Quality-of-Life Features

-   [ ] Screenshot capture from a configurable hotkey
-   [ ] Screenshot annotation or note support
-   [ ] Optional gameplay recording
-   [ ] Configurable storage locations
-   [ ] Data retention and cleanup settings
-   [ ] Search across sessions and reports
-   [ ] Tags for games, sessions, and reports
-   [ ] Custom report templates
-   [ ] Custom severity and category options
-   [ ] Portable diagnostic export packages
-   [ ] Keyboard shortcuts for common QA actions
-   [ ] High-DPI and multi-monitor UI support
-   [ ] Clear sensor availability and data-source indicators
-   [ ] Graceful behavior when a monitoring source is unavailable

------------------------------------------------------------------------

## Python and QML Implementation Guidelines

-   [ ] Keep application logic and system integration in Python
-   [ ] Use QML for presentation and user interaction
-   [ ] Expose Python functionality to QML through clear, typed
    interfaces
-   [ ] Keep long-running monitoring and file operations off the UI
    thread
-   [ ] Use signals to send updates from Python services to QML
-   [ ] Keep hardware and process monitoring behind replaceable Python
    service interfaces
-   [ ] Validate and handle external files such as CSVs and logs
-   [ ] Store local settings and session data using a documented schema
-   [ ] Add tests for Python services and data processing
-   [ ] Test packaged Windows builds, not only development runs
-   [ ] Handle missing permissions, unsupported sensors, and unavailable
    tools gracefully
-   [ ] Keep optional integrations from preventing the core launcher
    from starting

## Definition of Done

A feature should only be checked off when:

-   [ ] The feature is implemented
-   [ ] The QML interface is usable and handles loading, empty, and
    error states
-   [ ] Python-side behavior has been tested
-   [ ] Errors and unsupported conditions are handled
-   [ ] Data is saved and restored correctly when applicable
-   [ ] The feature has been tested in a packaged Windows build when
    applicable
-   [ ] Any relevant documentation has been updated

------------------------------------------------------------------------

## Backlog Notes

Use this section to record ideas that are not ready to schedule.

-   
-   
-   

## Decisions and Constraints

-   **Application languages:** Python and QML only.
-   **Primary platform:** Windows desktop.
-   **Primary purpose:** Game QA, diagnostics, performance
    investigation, and bug reporting.
-   **Offline-first:** Core launcher and local QA workflows should
    remain useful without a server connection.
-   **Data ownership:** Users should be able to review and choose what
    diagnostic information is attached to a report.
