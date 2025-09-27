# Changelog

All notable changes to the DLI-TEA project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-09-06

### Added
- **Complete 24-channel audio streaming system** for Digital Loggers Inc. devices
- **JSON-based configuration system** with per-channel settings
- **Preset management** for quick channel configuration switching
- **Production-ready Icecast integration** with multiple server support
- **Comprehensive test suite** for device detection and connection validation
- **Real-time monitoring and statistics** with performance tracking
- **Professional deployment documentation** including systemd service configuration
- **Security hardening** with proper user permissions and firewall configuration
- **Audio processing features** including gain control, filtering, and noise gate
- **Archiving system** for audio recording and retention
- **Error handling and reconnection logic** for robust operation
- **Multi-threaded architecture** for stable concurrent streaming

### Configuration System
- Per-channel enable/disable control
- Independent Icecast server configuration per channel
- Audio processing parameters (gain, filters, mute)
- Preset definitions for common channel groupings
- Global settings for device and streaming parameters
- Archive configuration for audio retention
- Monitoring and logging configuration

### Core Features
- **Device Detection**: Automatic Digital Loggers device discovery
- **FTDI Communication**: High-speed USB FIFO interface via pyftdi
- **Audio Parsing**: 24-channel audio data extraction and processing
- **Icecast Streaming**: Professional streaming server integration
- **Configuration Management**: Dynamic configuration loading and validation
- **Preset Switching**: Quick channel configuration changes
- **Status Monitoring**: Real-time streaming status and statistics

### Applications
- `main_configurable.py`: Primary application with full configuration support
- `main.py`: Simple streaming application for basic use cases
- `config_manager.py`: Configuration management and validation
- `dli_streamer.py`: Core streaming implementation

### Testing
- `tests/test_dli.py`: Device detection and connection tests
- `tests/test_data_reading.py`: Live data reading verification
- Comprehensive validation of all system components

### Documentation
- Complete installation guide for Linux systems
- Configuration reference with all parameters
- API documentation for developers
- Production deployment guide with systemd integration
- Security and performance optimization guides
- Troubleshooting documentation

### Examples
- Single channel streaming example
- Custom configuration programming example
- Real-time monitoring and statistics example
- Multi-server streaming configuration

### Deployment
- Systemd service configuration for production use
- Security hardening with proper user isolation
- Log rotation and monitoring setup
- Backup and recovery procedures
- Performance tuning recommendations

## [0.9.0] - 2025-09-05

### Added
- Initial device detection and analysis capabilities
- Basic FTDI FT245R USB FIFO communication
- Proof-of-concept Icecast streaming
- Device discovery and connection logic
- Basic audio data reading from Digital Loggers device

### Core Components
- `DLIAudioDevice` class for device communication
- `IcecastStreamer` class for audio streaming
- USB device detection and enumeration
- FTDI serial number handling and connection

### Testing
- Basic device detection tests
- Connection verification
- Live data reading validation

## [0.1.0] - 2025-09-04

### Added
- Project initialization and basic structure
- USB device analysis capabilities
- FTDI device detection for Digital Loggers hardware
- Initial pyusb integration for USB communication
- Basic project documentation and README

### Infrastructure
- Python project setup with uv package manager
- pyproject.toml configuration
- Basic dependency management
- Initial USB device analysis tools

---

## Development Notes

### Version 1.0.0 Highlights

This release represents a complete, production-ready audio streaming solution for Digital Loggers Inc. 24-channel devices. The system has been thoroughly tested and includes:

**Professional Features:**
- Enterprise-grade configuration management
- Robust error handling and recovery
- Performance monitoring and statistics
- Security hardening for production deployment
- Comprehensive documentation and examples

**Technical Achievements:**
- Stable multi-channel concurrent streaming
- Dynamic configuration without restart
- Real-time audio processing and filtering
- Professional Icecast server integration
- Automated device detection and connection

**Production Ready:**
- Systemd service integration
- Security isolation and permissions
- Log management and rotation
- Performance optimization
- Backup and recovery procedures

### Migration from 0.x

Users upgrading from earlier versions should:

1. **Configuration Migration**: The configuration format has been completely redesigned. Use the new `config.json` format as documented.

2. **Application Changes**: Replace `main.py` calls with `main_configurable.py` for full feature access.

3. **Testing**: Run the complete test suite to verify compatibility with your hardware.

4. **Deployment**: Follow the new deployment guide for production installations.

### Known Issues

- **Icecast Connection Limits**: Default Icecast configurations may limit concurrent sources. Adjust `sources` limit in icecast.xml for full 24-channel streaming.

- **USB Bandwidth**: High-bitrate streaming of all 24 channels may approach USB 2.0 bandwidth limits. USB 3.0 recommended for maximum performance.

### Future Enhancements

Planned for future releases:
- Web-based configuration interface
- Advanced audio processing and effects
- Multiple format support (FLAC, AAC)
- Database integration for configuration management
- Advanced monitoring with metrics export
- Load balancing across multiple Icecast servers
