%if !0%{?os2_version}
%bcond tests 1
%bcond pkcs11 %[0%{?fedora} < 43 && %{undefined rhel}]
%bcond libproxy %{undefined rhel}
%else
%bcond tests 0
%bcond pkcs11 0
%bcond libproxy 0
%endif

# Disable automatic .la file removal
%global __brp_remove_la_files %nil

Summary: HTTP and WebDAV client library
Name: neon
Version: 0.37.1
%if !0%{?os2_version}
Release: %autorelease
%else
Release: 1%{?dist}
%endif
License: LGPL-2.0-or-later
URL: https://notroj.github.io/neon/
%if !0%{?os2_version}
Source0: https://notroj.github.io/neon/neon-%{version}.tar.gz
Patch0: neon-0.34.0-multilib.patch
%else
Vendor: bww bitwise works GmbH
%scm_source github https://github.com/bitwiseworks/%{name}-os2 %{version}-os2
# DEF files to create forwarders for version 0.30 (the dll name was wrong there)
Source10: neon30.def
%endif

%if !0%{?os2_version}
BuildRequires: expat-devel, openssl-devel, zlib-devel, krb5-devel
BuildRequires: pkgconfig, make, gcc, libntlm-devel
%else
BuildRequires: expat-devel, openssl-devel, zlib-devel
BuildRequires: pkgconfig, make, gcc
%endif
%if %{with pkcs11}
BuildRequires: pakchois-devel
%endif
%if %{with libproxy}
BuildRequires: libproxy-devel
%endif
%if %{with tests}
# SSL tests require openssl binary, PKCS#11 testing need certutil
BuildRequires: /usr/bin/perl, /usr/bin/openssl, /usr/bin/certutil
%endif

%description
neon is an HTTP and WebDAV client library, with a C interface;
providing a high-level interface to HTTP and WebDAV methods along
with a low-level interface for HTTP request handling.  neon
supports persistent connections, proxy servers, Basic, Digest and
Kerberos authentication, and has complete SSL/TLS support.

%package devel
Summary: Development libraries and C header files for the neon library
Requires: neon = %{version}-%{release}, openssl-devel, zlib-devel, expat-devel
Requires: pkgconfig
# Documentation is GPLv2+
License: LGPL-2.0-or-later AND GPL-2.0-or-later

%description devel
The development library for the C language HTTP and WebDAV client library.

%if 0%{?os2_version}
%debug_package
%endif

%prep
%if !0%{?os2_version}
%autosetup -p1 -S gendiff
%else
%scm_setup

# Prepare forwarder DLLs.
for m in %{SOURCE10}; do
  cp ${m} .
done

# create a .version file for configure.in
if test ! -f .version; then
   # Building from SVN rather than in a release
   echo %{version}-%{release} > .version
   # for the documentation:
   date +"%e %B %Y" | tr -d '\n' > doc/date.xml
   echo %{version}-%{release} > doc/version.xml
fi
autoreconf -fvi
%endif

# prevent installation of HTML docs
sed -i '/^install-docs/s/install-html//' Makefile.in

%build
%if 0%{?os2_version}
export LDFLAGS="$LDFLAGS -Zargs-wild -Zargs-resp -lcx"
export LIBS="-lcx"
# Set BUILDLEVEL to be embedded to all DLLs built with Libtool.
export LT_BUILDLEVEL="@#%{vendor}:%{version}-%{release}#@##1## `LANG=C date +'%%d %%b %%Y %%H:%%M:%%S'`     `uname -n`::::0::"
%endif
%configure --with-expat --enable-shared --disable-static \
        --enable-warnings \
        --with-ssl=openssl --enable-threadsafe-ssl=posix \
%ifarch s390x
        --without-libntlm \
%endif
%if %{with libproxy}
        --with-libproxy \
%else
        --without-libproxy \
%endif
%if %{with pkcs11}
        --with-pakchois
%else
        --without-pakchois
%endif
%make_build
%if 0%{?os2_version}
make docs
make compile-gmo
%endif

%install
rm -rf $RPM_BUILD_ROOT
%make_install

%if 0%{?os2_version}
# Generate & install forwarder DLLs.
gcc -Zomf -Zdll -nostdlib neon30.def -l%{buildroot}%{_libdir}/neon27.dll -lend -o $RPM_BUILD_ROOT/%{_libdir}/neon30.dll
%endif

sed -ri "/^dependency_libs/{s,-l[^ ']*,,g}" \
      $RPM_BUILD_ROOT%{_libdir}/libneon.la

%find_lang %{name}

%if %{with tests}
%check
export TEST_QUIET=0
if make %{?_smp_mflags} check; then
    : PASS
else
    : FAIL
    cat test/child.log || true
    cat test/debug.log || true
    exit 1
fi
%endif

%if !%{?os2_version}
%ldconfig_scriptlets
%endif

%files -f %{name}.lang
%doc AUTHORS src/COPYING.LIB NEWS README* THANKS
%if !%{?os2_version}
%{_libdir}/*.so.*
%else
%{_libdir}/*.dll
%endif

%files devel
%{_bindir}/*
%{_includedir}/*
%{_libdir}/pkgconfig/neon.pc
%{_mandir}/man1/*
%{_mandir}/man3/*
%{_libdir}/*.*a
%if !%{?os2_version}
%{_libdir}/*.so
%endif

%changelog
* Thu Dec 03 2026 Silvan Scherrer <silvan.scherrer@aroa.ch> 0.37.1-1
- updated neon to 0.37.1
- resync spec with fedora version

* Tue Sep 23 2014 Silvan Scherrer <silvan.scherrer@aroa.ch> 0.30.0-1
- updated neon to 0.30.0
