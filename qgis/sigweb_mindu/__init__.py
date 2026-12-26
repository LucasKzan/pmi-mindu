def classFactory(iface):
    from .plugin import PluginSigweb

    return PluginSigweb(iface)
