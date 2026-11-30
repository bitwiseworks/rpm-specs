Summary: OS/2 specific RPM macros and scripts
Name: os2-rpm
Version: 3.0
Release: 2%{?dist}
License: GPLv2+
Group: Development/System
Vendor: bww bitwise works GmbH

BuildArch: noarch

# Minimum required rpm version
%global rpmver_min 4.15.1-10
Requires: rpm >= %{rpmver_min}

Provides: system-rpm-config = %{version}-%{release}

# As we integrated the wpi4rpm rpm here, obsolete the old package
Obsoletes: wpi4rpm < 0.9.8
Provides:  wpi4rpm = 0.9.8

# We use package_name etc.
BuildFeatures: package-context

# os2_realpath2* macro dependency
Requires: %{_bindir}/realpath2.exe

# Current wps-object version installed by the spec
%global wps_object_ver wps-object-2
%global wps_object_exe %{wps_object_ver}.exe

# Virtual package for runtime dependencies in packages using wps_ macros
Provides: %{name}-wps = %{version}-%{release}
# Manually created and owned WPS objects
Requires: os2-base-wps
Provides: wps_object(RPM_APPS)
# For wps-* script runtime dependencies
Requires: coreutils
Requires: %{_bindir}/realpath2.exe
# For own scriptlets
Requires(pre,preun,post,postun): coreutils
# For wps-object v1 fake root detection on downgrade
Requires(preun): gawk
# Retire bww-ressources-rpm
Obsoletes: bww-resources-rpm < 1.1.6
Provides:  bww-resources-rpm = 1.1.6

BuildRequires: rexx_exe

Source0: macros.os2
Source1: brp-strip-os2
Source2: find-legacy-runtime.sh
Source3: macros.scm
Source4: macros.cfg
Source5: macros.wps
Source6: %{wps_object_ver}.cmd
Source7: warpin-conflicts.cmd
Source8: getbootdrive.cmd
Source9: wpi4rpm.cmd
Source10: macros.scm_pwd
Source11: macros.vpath
Source12: macros.perl-srpm
Source13: wps-prepare-manifests
Source14: wps-migrate-statedir
Source15: wps-manifest-triggers
Source16: macros.wps-pkg
Source17: wps_object.attr
Source18: wps-manifest-deps
Source19: folder.ico
Source20: folder-open.ico
Source21: cube-wrapper

# This is necessary due to a silly "Provides: os2-rpm" in os2-rpm-build-0-1
Conflicts: os2-rpm-build <= 0-1

%description
OS/2 specific RPM macros and scripts necessary to install RPM packages on
the OS/2 operating system.

%package cube
Summary: OS/2 specific RPM macros and scripts to manage config files with CUBE
Requires: %{name} = %{version}-%{release}
Requires: cube >= 3.1
# For cube-wrapper script runtime dependencies
Requires: coreutils
Requires: %{_bindir}/realpath2.exe
# Mark as a replacement for older os2-rpm which provided CUBE
Obsoletes: %{name} < 3

%description cube
OS/2 specific RPM macros and scripts necessary to change OS/2 configuration
files with CUBE from RPM packages.

%package build
Summary: OS/2 specific RPM macros and scripts to build RPM packages
Requires: %{name} = %{version}-%{release}
Requires: rpm-build >= %{rpmver_min}
# For wps-manifest-deps
Requires: gawk
# Retire bww-resources-rpm-build
Obsoletes: bww-resources-rpm-build < 1.1.6
Provides:  bww-resources-rpm-build = 1.1.6

%description build
OS/2 specific RPM macros and scripts necessary to build RPM packages for
the OS/2 operating system.

%global wps_object_statedir %{_localstatedir}/lib/rpm-wps

# Templated values of macros supplied by our own macros.os2
# TODO: use %{macrobody:} and remove expansion below once we update to RPM 4.16
%define _rpmconfigdir_os2_t %%{_rpmconfigdir}/%%{_vendor}
%define os2_wpsdir_t %%{_datadir}/os2/wps
%define os2_wps_manifestdir_t %%{os2_wpsdir}/manifests
%define os2_icondir_t %%{_datadir}/os2/icons
%define os2_langdir_t %%{_datadir}/os2/lang
%define os2_bookdir_t %%{_datadir}/os2/book
%define os2_helpdir_t %%{_datadir}/os2/help
# Expand templates for the spec and for bootstrapping macros.os2
%global _rpmconfigdir_os2 %{expand:%{_rpmconfigdir_os2_t}}
%global os2_wpsdir %{expand:%{os2_wpsdir_t}}
%global os2_wps_manifestdir %{expand:%{os2_wps_manifestdir_t}}
%global os2_icondir %{expand:%{os2_icondir_t}}
%global os2_langdir %{expand:%{os2_langdir_t}}
%global os2_bookdir %{expand:%{os2_bookdir_t}}
%global os2_helpdir %{expand:%{os2_helpdir_t}}

# Add rpm_macro provides from macros.os2 except standard macro overrides
# TODO: Move genuine macros to a separate file under macros.d and leave only
# standard macro overrides in macros.os2, then adding macros.os2 here (and the
# filtering expression) can be safely dropped
%global __rpm_macro_path %{__rpm_macro_path}|^%{_rpmconfigdir_os2}/macros$
%global __provides_exclude %{?__provides_exclude:%{__provides_exclude}|}^rpm_macro\\((_pkgdocdir|_docdir_fmt|_tmppath|_vendor.*)\\)$

%prep
# Move all sources to build subdir to reference them by name instead of SOURCEx
%setup -n "%{name}" -Tc
%{__cp} -a %{sources} .

# Bootstrap unexpanded values of macros supplied by our own macros.os2
%{__sed} \
  -e 's|@RPMCONFIGDIR_OS2@|%{_rpmconfigdir_os2_t}|' \
  -e 's|@OS2_WPSDIR@|%{os2_wpsdir_t}|' \
  -e 's|@OS2_WPS_MANIFESTDIR@|%{os2_wps_manifestdir_t}|' \
  -e 's|@OS2_ICONDIR@|%{os2_icondir_t}|' \
  -e 's|@OS2_LANGDIR@|%{os2_langdir_t}|' \
  -e 's|@OS2_BOOKDIR@|%{os2_bookdir_t}|' \
  -e 's|@OS2_HELPDIR@|%{os2_helpdir_t}|' \
  -i macros.os2

# Propagate statedir and logfile to wps-object (it appends /@unixroot itself)
wps_object_statedir_no_ux="%{wps_object_statedir}"
wps_object_statedir_no_ux="${wps_object_statedir_no_ux#/@unixroot}"
wps_object_logfile_no_ux="%{_var}/log/wps-object.log"
wps_object_logfile_no_ux="${wps_object_logfile_no_ux#/@unixroot}"
%{__sed} \
  -e "s|/var/lib/rpm-wps|$wps_object_statedir_no_ux|" \
  -e "s|/var/log/wps-object.log|$wps_object_logfile_no_ux|" \
  -i %{wps_object_ver}.cmd

%build
# Create exe out of the cmd files
for f in *.cmd ; do
  rexx2vio "$f" "${f%.cmd}.exe"
done

%install
%{__mkdir_p} %{buildroot}%{_rpmconfigdir_os2}
%{__install} -p -m 644 macros.os2 %{buildroot}%{_rpmconfigdir_os2}/macros
%{__install} -p -m 755 -t %{buildroot}%{_rpmconfigdir_os2} \
  brp-strip-os2 find-legacy-runtime.sh wps-prepare-manifests wps-migrate-statedir \
  wps-manifest-triggers wps-manifest-deps cube-wrapper
%{__install} -D -p -m 644 -t %{buildroot}%{_fileattrsdir} wps_object.attr

%{__mkdir_p} %{buildroot}%{_rpmmacrodir}
%{__install} -p -m 644 -t %{buildroot}%{_rpmmacrodir} \
  macros.scm macros.cfg macros.wps macros.wps-pkg macros.vpath macros.perl-srpm
%{__mkdir_p} %{buildroot}%{_sysconfdir}/rpm
%{__install} -p -m 644 -t %{buildroot}%{_sysconfdir}/rpm macros.scm_pwd

%{__mkdir_p} %{buildroot}%{os2_wps_manifestdir}
%{__mkdir_p} %{buildroot}%{wps_object_statedir}

# Install icons
%{__mkdir_p} %{buildroot}%{os2_icondir}/%{name}
%{__install} -p -m 444 -t %{buildroot}%{os2_icondir}/%{name} folder.ico
%{__install} -p -m 444 -t %{buildroot}%{os2_icondir}/%{name} folder-open.ico

# Install OS/2 Rexx scripts
for f in *.exe ; do
  %{__install} -p -m 755 $f %{buildroot}%{_rpmconfigdir_os2}/$f
  %{__ln_s} --relative %{buildroot}%{_rpmconfigdir_os2}/$f %{buildroot}%{_rpmconfigdir}/${f%.exe}
done

# Symlink the current wps-object to v1 for legacy RPMs and create a special .exe
# wrapper that overrides UNIXROOT for v2 to detect fake root installs (see #27)
# NOTE: The wrapper is a shell script but it carries .exe (and calls the symlink
# with a trailing dot to suppress .exe appending and recursion) because this is
# what legacy RPMs that need UNIXROOT override call from their legacy scriptlets
%{__ln_s} %{wps_object_exe} %{buildroot}%{_rpmconfigdir_os2}/wps-object
echo '#!%{_bindir}/sh
UNIXROOT=$(%{_bindir}/realpath2.exe /@unixroot) %{_rpmconfigdir_os2}/wps-object. "$@"
' > %{buildroot}%{_rpmconfigdir_os2}/wps-object.exe
%{__ln_s} --relative %{buildroot}%{_rpmconfigdir_os2}/wps-object.exe %{buildroot}%{_rpmconfigdir}/wps-object

%{__install} -D -p -m 755 wpi4rpm.exe %{buildroot}%{_bindir}/wpi4rpm.exe
%{__install} -D -p -m 755 warpin-conflicts.exe %{buildroot}%{_rpmconfigdir}/warpin-conflicts.exe

%files
%dir %{_rpmconfigdir_os2}
%dir %{os2_icondir}
%dir %{os2_wpsdir}
%dir %{os2_wps_manifestdir}
%dir %{wps_object_statedir}
%ghost %dir %{wps_object_statedir}/packages
%{_rpmconfigdir_os2}/macros
%{_rpmconfigdir_os2}/*.exe
%{_rpmconfigdir_os2}/wps-object
%{_rpmconfigdir}/wpi4rpm
%{_rpmconfigdir}/warpin-conflicts*
%{_rpmconfigdir}/wps-object*
%{_rpmconfigdir}/getbootdrive
%{_bindir}/wpi4rpm.exe
%{os2_icondir}/%{name}
%{_rpmconfigdir_os2}/wps-migrate-statedir
%{_rpmconfigdir_os2}/wps-manifest-triggers

%files cube
%{_rpmconfigdir_os2}/cube-wrapper

%files build
%{_rpmconfigdir_os2}/brp-strip-os2
%{_rpmconfigdir_os2}/find-legacy-runtime.sh
%{_rpmconfigdir_os2}/wps-prepare-manifests
%{_rpmconfigdir_os2}/wps-manifest-deps
%{_fileattrsdir}/wps_object.attr
%{_rpmmacrodir}/macros.scm
%config(noreplace) %{_sysconfdir}/rpm/macros.scm_pwd
%{_rpmmacrodir}/macros.vpath
%{_rpmmacrodir}/macros.perl-srpm
%{_rpmmacrodir}/macros.wps
%{_rpmmacrodir}/macros.wps-pkg
%{_rpmmacrodir}/macros.cfg

#------------------------------------------------------------------------
# New WPS object support begin
#
# NOTE: In the 4.x version, we should move the WPS stuff to a wps sub-package
# (now it's virtual) to avoid the mess. We can't use the real sub-package now
# because of the code that supports downgrades to legacy wps-object v1 which
# would be not reliably possible after the os2-rpm -> os2-rpm-wps split (no way
# to know if the split package alone is finally removed or it's a downgrade to a
# pre-split version). After the split we should drop this legacy downgrade code
# entirely (downgrading 4.x -> 3.x -> 2.x will still be supported).

# Simplified versions of wps_object_* macros (may not be installed yet)
# NOTE: Always override UNIXROOT for v2 to detect fake root installs (see #27)
%global wps_object UNIXROOT=$unixroot %{_rpmconfigdir_os2}/%{wps_object_exe}
%define wps_object_pkg() %wps_object %{1} %{package_name}:%{package_evr} %{?2:'%{2}'}
%global wps_object_v1 %{_rpmconfigdir_os2}/wps-object.exe
%define wps_object_v1_pkg() %wps_object_v1 %{1} %{package_name} %{?2:'%{2}'}

# Record EVR of the package version being removed/upgraded-from
# TODO: RPM 4.15 doesn't have preuntrans (appeared in 4.19), abuse
# transfiletriggerun to get the same effect until we upgrade RPM.
%transfiletriggerun -- %{wps_object_statedir}
echo "%{package_evr}" > "%{wps_object_statedir}.evr-out"

%pre
# Suppress WPS object manifest install/remove triggers for os2-rpm own upgrades
# and reinstalls (new installs, including upgrades from legacy, should run them)
if [ $1 -ne 1 ]; then # upgrade/reinstall
  if [ -f "%{wps_object_statedir}.evr-out" ]; then
    : > "%{wps_object_statedir}.no-triggers"
  fi
fi

%post
# Cache actual UNIXROOT once for wps_object
unixroot=$(%{_bindir}/realpath2.exe /@unixroot)
# Remove the pre suppress marker
%{__rm} -f "%{wps_object_statedir}.no-triggers"
# Record EVR of the package version being instaleld/upgraded-to
# + Hook in to upgrade the WPS object state
echo "%{package_evr}" > "%{wps_object_statedir}.evr-in" && \
%{_rpmconfigdir_os2}/wps-migrate-statedir "%{wps_object_statedir}" up
# Create our own WPS objects (only if migration succeeded)
if [ $? = 0 ]; then
  # First, attach RPM_DOCDIR and RPM_LICENSEDIR to regular RPM doc and license
  # directories and set icons & view mode for them (shadows don't allow it)
  %wps_object /setdata '((%{_defaultdocdir}))' 'OBJECTID=<RPM_DOCDIR>;ICONFILE=((%{os2_icondir}/%{name}/folder.ico));ICONNFILE=1,((%{os2_icondir}/%{name}/folder-open.ico));DEFAULTVIEW=ICON;ICONVIEW=FLOWED,MINI;ALWAYSSORT=YES;DEFAULTSORT=-1;NODELETE=YES;NORENAME=YES'
  %wps_object /setdata '((%{_defaultlicensedir}))' 'OBJECTID=<RPM_LICENSEDIR>;ICONFILE=((%{os2_icondir}/%{name}/folder.ico));ICONNFILE=1,((%{os2_icondir}/%{name}/folder-open.ico));DEFAULTVIEW=ICON;ICONVIEW=FLOWED,MINI;ALWAYSSORT=YES;DEFAULTSORT=-1;NODELETE=YES;NORENAME=YES'
  # Then, create RPM_DOCDIR and RPM_LICENSEDIR shadows in Help Center (note: use
  # paths in SHADOWID to also attach .LONGNAME titles to the directories)
  %wps_object_pkg /create %{quote:RPM_DOCDIR_WP_ASSISTANCE_SHADOW:WPShadow|!RPM Package Documentation|<WP_ASSISTANCE>|SHADOWID=((%{_defaultdocdir}));NODELETE=YES;NORENAME=YES}
  %wps_object_pkg /create %{quote:RPM_LICENSEDIR_WP_ASSISTANCE_SHADOW:WPShadow|!RPM Package Licenses|<WP_ASSISTANCE>|SHADOWID=((%{_defaultlicensedir}));NODELETE=YES;NORENAME=YES}
  # Last, the common RPM Applications WPS folder in Programs
  %wps_object_pkg /create %{quote:RPM_APPS:WPFolder|RPM Applications|<WP_PROGRAMSFOLDER>|ICONFILE=((%{os2_icondir}/%{name}/folder.ico));ICONNFILE=1,((%{os2_icondir}/%{name}/folder-open.ico));NODELETE=YES;NORENAME=YES}
  # Migrate objects to RPP_APPS, if any
  errors=0
  if [ -f "%{wps_object_statedir}.migrate-objects" ]; then
    while IFS= read -r obj || [ -n "$obj" ]; do
      %wps_object /move "$obj" '<RPM_APPS>' || errors=$((errors+1))
    done < "%{wps_object_statedir}.migrate-objects"
    if [ $errors = 0 ] && [ ! -f "%{wps_object_statedir}.evr-out" ]; then
      # Migrated from legacy, destroy legacy WP_BWW* objects
      %wps_object /destroy '<WP_BWWHELPSHADOW>'
      %wps_object /destroy '<WP_BWWAPPS>'
      %wps_object /destroy '<WP_BWWDOC>'
      %wps_object /destroy '<WP_BWWHELP>'
    fi
  fi
fi
%{__rm} -f "%{wps_object_statedir}.migrate-objects"

%preun
# Cache actual UNIXROOT once for wps_object
unixroot=$(%{_bindir}/realpath2.exe /@unixroot)
if [ ! -f "%{wps_object_statedir}.evr-in" ]; then
  # Final removal or downgrade to legacy os2-rpm, process manifest deletions
  # (otherwise, transfiletriggerpostun and transfiletriggerin will do the job)
  "%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" delete
fi
# Suppress WPS object manifest install/remove triggers for os2-rpm itself
: > "%{wps_object_statedir}.no-triggers"
downgraded_to_legacy=
if [ $1 -ne 0 ]; then # not a final removal
  # Hook in to downgrade the WPS object state
  %{_rpmconfigdir_os2}/wps-migrate-statedir "%{wps_object_statedir}" down
  if [ $? = 0 ]; then
    if [ ! -f "%{wps_object_statedir}.evr-in" ]; then
      # Successful downgrade to legacy, create legacy WP_BWW* objects
      downgraded_to_legacy=1
      %wps_object /construct 'WPFolder|bitwiseworks Help Center|<WP_ASSISTANCE>|OBJECTID=<WP_BWWHELP>;SHOWALLINTREEVIEW=YES;ICONRESOURCE=60,PMWP.DLL;ICONNRESOURCE=83,PMWP.DLL;BACKGROUND=((%{_datadir}/os2/bww/bwwfbkg.bmp));ALWAYSSORT=YES;DEFAULTSORT=-1;DEFAULTVIEW=TREE;NODELETE=YES;'
      %wps_object /construct 'WPShadow|Package Documentation|<WP_BWWHELP>|OBJECTID=<WP_BWWDOC>;SHADOWID=((%{_datadir}/doc));'
      %wps_object /construct 'WPFolder|bitwiseworks Apps and Ports|<WP_PROGRAMSFOLDER>|OBJECTID=<WP_BWWAPPS>;ICONRESOURCE=1,BWWRES.DLL;ICONNFILE=((%{_datadir}/os2/bww/bwwfldro.ico));BACKGROUND=((%{_datadir}/os2/bww/bwwfbkg.bmp));ICONVIEW=FLOWED;'
      %wps_object /construct 'WPShadow|bitwiseworks Help Center|<WP_BWWAPPS>|OBJECTID=<WP_BWWHELPSHADOW>;SHADOWID=<WP_BWWHELP>;'
      # Migrate objects to WP_BWWAPPS, if any
      if [ -f "%{wps_object_statedir}.migrate-objects" ]; then
        while IFS= read -r obj || [ -n "$obj" ]; do
          %wps_object /move "$obj" '<WP_BWWAPPS>'
        done < "%{wps_object_statedir}.migrate-objects"
      fi
    fi
  fi
  %{__rm} -f "%{wps_object_statedir}.migrate-objects"
fi
# Delete our own WPS objects
if [ -n "$downgraded_to_legacy" ]; then
  # v1 does not support fake root detection, do it here
  config_ux=$(%{_bindir}/gawk -F= 'toupper($1) ~ /^[ \t]*SET[ \t]+UNIXROOT[ \t]*$/ { gsub(/^[ \t]+|[ \t\r]+$/, "", $2); print $2 }' /@system_drive/config.sys)
  if [ -n "$config_ux" ]; then
    # NOTE: Enforce trailing slash for bare drive letters for realpath2
    config_ux=$(%{_bindir}/realpath2.exe "$config_ux"/)
  fi
  if [ -n "$config_ux" ] && [ "$config_ux" = "$unixroot" ]; then
    %wps_object_v1_pkg /deleteall
  else
    echo "WARNING: Skipping wps-object /deleteall: UNIXROOT in CONFIG.SYS is not $unixroot"
  fi
else
  %wps_object_pkg /deleteall
fi
# An unexpected failure above will prevent pacakge removal, we don't want this
exit 0

%postun
# Remove the preun suppress marker
%{__rm} -f "%{wps_object_statedir}.no-triggers"
# Covers final removal cleanup
%{__rm} -f "%{wps_object_statedir}.evr-"*

%posttrans
# Covers initial install cleanup
%{__rm} -f "%{wps_object_statedir}.evr-"*
# Try to remove the old BWW resources dir (unowned by bww-resources-rpm)
if [ -d "%{_datadir}/os2/bww" ]; then
  %{_bindir}/rmdir "%{_datadir}/os2/bww" || :
fi

# Save outgoing WPS object manifests before same-EVR replacements overwrite them
%transfiletriggerun -- %{os2_wps_manifestdir}
"%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" save

# Trigger to process incoming WPS object manifests installed by other packages
%filetriggerin -- %{os2_wps_manifestdir}
if [ ! -f "%{wps_object_statedir}.no-triggers" ]; then
  "%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" install
fi

# Trigger to process outgoing WPS object manifests removed by other packages
# (set priority to < 10000 to make it run after preun)
%filetriggerun -P 9999 -- %{os2_wps_manifestdir}
if [ ! -f "%{wps_object_statedir}.no-triggers" ]; then
  "%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" remove
fi

# Process all incoming/outgoing WPS object manifests at once
# (covers the case when there are only outgoing manifests)
%transfiletriggerpostun -- %{os2_wps_manifestdir}
"%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" process

# Process all incoming/outgoing WPS object manifests at once
# (covers the case when there are only incoming manifests)
%transfiletriggerin -- %{os2_wps_manifestdir}
"%{_rpmconfigdir_os2}/wps-manifest-triggers" "%{wps_object_statedir}" "%{os2_wps_manifestdir}" process

# New WPS object support end
#------------------------------------------------------------------------

%changelog
* Sun Nov 29 2026 Dmitrii Kuminov <coding@dmik.org> 3.0-2
- Add forgotten os2_wpsdir to macros.os2

* Sun Nov 29 2026 Dmitrii Kuminov <coding@dmik.org> 3.0-1
- Bump minimum rpm version to 4.15.1-10 (package-context addon, _shlibext)
- Use _rpmmacrodir for macros.d location
- Redefine _shlibext/_shlibextmask to .dll, _implibext to _dll.a on OS/2
- Set _readonly_docfiles to 1 on OS/2
- Add _safe_macro_name, _error_loc, _main_evr and _evr_cmp and _shescape macros
- Use _error_loc in macros.scm
- Add __realpath2 and os2_realpath2* macros
- Add _os2_drive, _os2_os2dir, _os2_sysdir, _os2_sysconfig macros
- Move macros.wps and macros.cfg to os2-rpm-build (not a runtime dependency)
- Update wps-object to v2.0
- Add wps_object_delete_batch and wps_object_setdata macros
- Update wps_object_ macro documentation
- Change WPS state dir from /var/cache/rpm/wps to /var/lib/rpm-wps
- Add macros.wps-pkg with wps_pkg_ macros
- Add WPS object auto-dependency generators
- Add os2_wps_manifestdir macro for WPS object manifests (/usr/share/os2/wps)
- Add os2_icondir macro for apps and WPS objects (/usr/share/os2/icons)
- Provide RPM_APPS WPS object, create doc and licenses dir shadows
- Provide virtual os2-rpm-wps package
- Add cube sub-package:
- - Require cube >= 3.1
- - Add cube-wrapper, cube_begin, cube_end and __cube macros, remove cube macro

* Mon Oct 26 2026 Dmitrii Kuminov <coding@dmik.org> 2-2
- Add 'rsync' and 'dir' SCM types, fix SCM type validity checks
- Avoid warnings by making .exe symlinks relative

* Tue Sep 1 2026 Dmitrii Kuminov <coding@dmik.org> 2-1
- Add _vendor_optflags to /usr/lib/rpm/pc/macros with needed GCC extensions
- Provide alternative install tree with pinned package versions
- Properly extend build flags using vendor macros
- scm_source: Use Curl to hide macros.scm_pwd credentials from logs
- scm_source: Allow to override __source_[scm|url|rev] from rpmbuild command line
- scm_setup: Auto-clean package downloads and source trees from previous builds
- Set _tmppath to TMPDIR or TMP or TEMP or /@unixroot/var/tmp as fallback
- Generate rpm_macro provides from macros.os2 (in addition to macros.d macros)
- Require minimum RPM version 4.15.1-6

* Fri Apr 24 2026 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-13
- add macros.perl-srpm, as those got eliminated with rpm >= 4.15

* Thu Oct 30 2025 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-12
- add _docdir_fmt macro
- removed the version part in the pgkdocdir macro

* Fri Aug 25 2023 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-11
- add macros.vpath and enhance macros with some build flags

* Mon Sep 07 2020 Herwig Bauernfeind <herwig.bauernfeind@bitwiseworks.com> 1-10
- streamline DATBAS_?.INI detection code in wpi4rpm

* Thu Nov 07 2019 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-9
- fix a CRLF vs LF issue in getbootdrive.cmd

* Mon Aug 12 2019 Dmitriy Kuminov <coding@dmik.org> 1-8
- scm_setup: Support github tags starting with `v` (nasty GitHub bug).

* Mon May 27 2019 Herwig Bauernfeind <herwig.bauernfeind@bitwiseworks.com> 1-7
- chg warpin-conflicts to look for rpmdummy entries as well

* Mon Jan 21 2019 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-6
- fix scm_macro to work with noarch only spec as well

* Tue Nov 27 2018 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-5
- some rather old packages still need warpin-conflicts at the old location,
  so copy it there as well ticket #321

* Sun Nov 11 2018 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-4
- add the possibility to have password protected github projects

* Mon Aug 20 2018 Silvan Scherrer <silvan.scherrer@aroa.ch> 1-3
- copy wpi4rpm also to %{_bindir} ticket #308
- don't add an extention to symlinks

* Mon Apr 23 2018 Dmitriy Kuminov <coding@dmik.org> 1-2
- Fix os2_fwdslashes and os2_backslashes that would return garbage at the end.
- Remove useless os2_dos_path_f and add os2_expand_unixroot instead.

* Tue Feb 20 2018 Herwig Bauernfeind <herwig.bauernfeind@bitwiseworks.com> 1-1
- Unify format of error messages from wps-object, warpin-conflicts and wpi4rpm
- Integrate wpi4rpm into os2-rpm (as we don't want to add a
  Provides wpi4rpm=version, we changed the spec version to 1)

* Wed Oct 4 2017 Dmitriy Kuminov <coding@dmik.org> 0-5
- Work around kLIBC bug #379 when unzipping archives with long file names
  in scm_setup.

* Fri Jul 28 2017 Dmitriy Kuminov <coding@dmik.org> 0-4
- Add os2_langdir, os2_bookdir and os2_helpdir macros.
- Make os2_dos_path understand ';' as path separator.
- Make os2_dos_path replace /@unixroot with %UNIXROOT% rather its current value
  (build-time values may differ from install-time values so should not be used).
- Add os2_fwdslashes and os2_backslashes for easy slash conversion in paths.
- Add os2_expand_dos_vars to expand env.vars (should only be used with -e
  option in scriplets to cause install-time expansion, as well as os2_boot_drive
  and os2_unixroot_path).

* Mon Jul 10 2017 Silvan Scherrer <silvan.scherrer@aroa.ch> 0-3
- add a symlink to the *.exe, so old rpm still work

* Fri Jun 9 2017 Dmitriy Kuminov <coding@dmik.org> 0-2
- Change mistyped "Provides: os2-rpm" to "Requires" in os2-rpm-base.
- Move scm_source/scm_setup macros from rpm to os2-rpm-build sub-package.
- Better support for local git repos via file://.
- Move WPS/WarpIn macros from rpm to os2-rpm-build sub-package.
- Move config.sys macros from rpm to os2-rpm package.
- Move os2_boot_drive from rpm to os2-rpm package.
- Add os2_dos_path macro to convert from Unix paths to DOS paths.
- Add os2_unixroot_path macro (replaces former os2_unixroot_drive in rpm).
- Install main OS/2 macros file from os2-rpm as RPM installation scriptlets
  need some definitions from it.

* Thu Apr 6 2017 Dmitriy Kuminov <coding@dmik.org> 0-1
- Initial release.
