#pragma once

#include <ac.guid.h>
#include <string.h>
#include <stdint.h>
#include <vector>

typedef struct _ACSDK_Info
{
	int		major;
	int		minor;
	int		patch;
	int		build;

	char	name[128];
	char	description[256];
	char	company[128];
	char	category[64];
	char	builddate[64];
	ACGUID	guid;

	_ACSDK_Info()
		: major(0), minor(0), patch(0), build(0), name{}, description{}, company{}, category{}, builddate{}, guid{}
	{
	}

	_ACSDK_Info(
		int		_major,
		int		_minor,
		int		_patch,
		int		_build,

		const char* _name,
		const char* _description,
		const char* _company,
		const char* _category,
		const char* _builddate,
		const ACGUID& _guid)
		: major(_major), minor(_minor), patch(_patch), build(_build),  guid{ _guid }
	{
		memcpy(name, _name, sizeof(name));
		memcpy(description, _description, sizeof(description));
		memcpy(company, _company, sizeof(company));
		memcpy(category, _category, sizeof(category));
		memcpy(builddate, _builddate, sizeof(builddate));
	}
}ACSDK_Info, * PACSDK_Info;



