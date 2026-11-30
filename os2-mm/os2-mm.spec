Summary: OS/2 - eComStation 2.0 MMOS2
Name: os2-mm
Version: 0.1.0
Release: 1%{?dist}

License: free

Provides: dive.dll
Provides: mdm.dll
Provides: mmpm.dll

Provides: %{name}-wps = %{version}-%{release}
Provides: wps_object(MMPM2_FOLDER)

%description
Virtual package for OS/2 Multi Media subsystem

%files
# no files in a virtual package


%changelog
* Sun Nov 29 2026 Dmitrii Kuminov <coding@dmik.org> 0.1.0-1
- Provide virtual wps sub-package with standard WPS objects
