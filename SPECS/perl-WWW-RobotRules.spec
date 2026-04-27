Name:           perl-WWW-RobotRules
Version:        6.02
Release:        1%{?dist}

Summary:        robots.txt-derived permissions database
Summary(ru):    Правила robots.txt для роботов
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/WWW-RobotRules
Source0:        https://cpan.metacpan.org/authors/id/G/GA/GAAS/WWW-RobotRules-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(strict)

BuildRequires:  perl(AnyDBM_File)
BuildRequires:  perl(Carp)
BuildRequires:  perl(Fcntl)
BuildRequires:  perl(URI) >= 1.10
BuildRequires:  perl(vars)

Requires:       perl(URI) >= 1.10

Conflicts:      perl-libwww-perl < 6

# RU: Убираем недоописанные авто-зависимости (оставляем явный Requires выше).
# EN: Exclude under-specified auto-requires (keep the explicit Requires above).
%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}perl\\(URI\\)$

# RU: Не «предоставлять» приватную реализацию абстрактного класса.
# EN: Do not "provide" a private implementation of an abstract class.
%global __provides_exclude %{?__provides_exclude:%__provides_exclude|}perl\\(WWW::RobotRules::InCore\\)

%description
This module parses /robots.txt files as specified in "A Standard for Robot
Exclusion". Webmasters can use /robots.txt to forbid conforming robots from
accessing parts of their web site, and this module provides a convenient API to
apply these rules.

%description -l ru
Модуль парсит файлы /robots.txt по стандарту “A Standard for Robot Exclusion”.
Вебмастера с помощью /robots.txt могут запрещать корректным роботам доступ к
частям сайта; модуль предоставляет удобный интерфейс для чтения и применения
таких правил.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
BuildArch:      noarch

Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       coreutils
Requires:       perl-Test-Harness

%description -n %{name}-tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Набор тестов из исходников %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%prep
%autosetup -n WWW-RobotRules-%{version}

# RU: Нормализуем shebang в тестах, чтобы генераторы корректно распознали Perl-скрипты.
# EN: Normalize shebangs in tests so dependency generators recognize Perl scripts properly.
for F in t/*.t; do
    perl -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%{make_build}

%install
%{make_install}

%perl_process_packlist
%perl_gen_filelist

# RU: Устанавливаем тесты отдельным подпакетом tests.
# EN: Install tests as a separate tests subpackage.
mkdir -p %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}

# RU: Убираем «мусорные» тестовые данные, которые не нужны для запуска smoke-тестов.
# EN: Remove extra test data not needed for smoke test execution.
rm -rf %{buildroot}%{_libexecdir}/%{name}/t/misc

cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/bash
set -e
# t/rules-dbm.t writes into the current directory, so run from a temporary copy.
DIR=$(mktemp -d)
cp -a %{_libexecdir}/%{name}/* "$DIR"
pushd "$DIR" >/dev/null
prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
popd >/dev/null
rm -rf "$DIR"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%{_fixperms} -c %{buildroot}

%check
make test

%files -f %{name}.files
%doc Changes README

%files tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 6.02-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
